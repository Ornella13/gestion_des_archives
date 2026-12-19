import mimetypes
import os
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.clickjacking import xframe_options_exempt

from ..models import Document
from ..service_ocr import (
    extraire_texte_depuis_chemin,
    obtenir_statut_moteur_ocr,
    verifier_integrite_fichier,
)
from .ocr_texte import decodage_texte_scan_inverse
from .utils import enregistrer_trace_operation


def _chemin_fichier_existant(document):
    if document.fichier and hasattr(document.fichier, 'path') and os.path.exists(document.fichier.path):
        return document.fichier.path
    return None


@login_required(login_url='connexion')
def telechargement_original(request, pk):
    document = get_object_or_404(Document, pk=pk)
    chemin = _chemin_fichier_existant(document)
    if not chemin:
        raise Http404("Aucun fichier associé à ce document.")

    nom = document.nom_fichier or os.path.basename(chemin)
    enregistrer_trace_operation(request, document, "Téléchargement", f"Téléchargement du document {document.numero}")
    return FileResponse(open(chemin, 'rb'), as_attachment=True, filename=nom)


@login_required(login_url='connexion')
@xframe_options_exempt
def apercu_fichier(request, pk):
    document = get_object_or_404(Document, pk=pk)
    chemin = _chemin_fichier_existant(document)
    if not chemin:
        raise Http404("Fichier introuvable sur le serveur.")

    nom = document.nom_fichier or os.path.basename(chemin)
    if document.est_pdf or nom.lower().endswith('.pdf'):
        content_type = 'application/pdf'
    else:
        content_type = mimetypes.guess_type(chemin)[0] or 'application/octet-stream'

    response = FileResponse(open(chemin, 'rb'), content_type=content_type)
    response['Content-Disposition'] = f'inline; filename="{nom}"'
    response['Accept-Ranges'] = 'bytes'
    return response


@login_required(login_url='connexion')
def detail_document(request, pk):
    document = get_object_or_404(Document, pk=pk)
    chemin = _chemin_fichier_existant(document)
    file_exists = bool(chemin)
    file_size_formatted = ""

    if chemin:
        taille = os.path.getsize(chemin)
        if taille < 1024:
            file_size_formatted = f"{taille} o"
        elif taille < 1024 * 1024:
            file_size_formatted = f"{taille / 1024:.1f} Ko"
        else:
            file_size_formatted = f"{taille / (1024 * 1024):.2f} Mo"

    texte_propre = decodage_texte_scan_inverse(document.texte_scan or "")
    if texte_propre != (document.texte_scan or ""):
        document.texte_scan = texte_propre
        document.save(update_fields=['texte_scan'])

    etat_integrite = verifier_integrite_fichier(chemin, document.code_controle)
    enregistrer_trace_operation(request, document, "Consultation", f"Consultation du document {document.numero}")
    return render(request, 'fiche_document.html', {
        'document': document,
        'file_exists': file_exists,
        'file_size_formatted': file_size_formatted,
        'etat_integrite': etat_integrite,
        'ocr_status': obtenir_statut_moteur_ocr(),
        'current_year': timezone.now().year,
    })


@login_required(login_url='connexion')
def retraiter_ocr(request, pk):
    document = get_object_or_404(Document, pk=pk)
    chemin = _chemin_fichier_existant(document)
    if not chemin:
        messages.error(request, "Aucun fichier associé à ce document.")
        return redirect('detail_document', pk=document.pk)

    texte, msg = extraire_texte_depuis_chemin(chemin, document.titre)
    if texte:
        document.texte_scan = texte
        document.save(update_fields=['texte_scan', 'date_modif'])
        messages.success(request, f"{msg} Le texte a été mis à jour.")
    else:
        messages.warning(request, msg)

    return redirect('detail_document', pk=document.pk)


@login_required(login_url='connexion')
def sauvegarder_ocr(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if request.method == 'POST':
        document.texte_scan = (request.POST.get('texte_scan') or '').strip()
        document.save(update_fields=['texte_scan', 'date_modif'])
        messages.success(request, f"Le texte du document {document.numero} a été enregistré.")
    return redirect('detail_document', pk=document.pk)
