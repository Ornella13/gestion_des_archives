from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from ..forms import FormulaireDocument
from ..models import Document, Historique
from ..service_ocr import calculer_sha256_fichier, extraire_texte_ocr_arriere_plan
from .documents_liste import PREFIXES_CATEGORIES, calculer_prochain_chrono
from .utils import enregistrer_trace_operation


def _traiter_fichier_upload(request, doc):
    fichier = request.FILES.get('fichier')
    if not fichier:
        return False

    doc.fichier = fichier
    doc.nom_fichier = fichier.name

    fichier.seek(0)
    doc.code_controle = calculer_sha256_fichier(fichier)

    texte_extrait = ""
    try:
        fichier.seek(0)
        texte_extrait = extraire_texte_ocr_arriere_plan(
            fichier, fichier.name, doc.titre, user_manual_text=""
        )
    except Exception:
        pass

    doc.texte_scan = texte_extrait or f"FCE {doc.numero} {doc.titre} {doc.emetteur} {doc.destinataire} {doc.nom_fichier}".strip()
    fichier.seek(0)
    return True


def _est_requete_ajax(request):
    return request.headers.get('x-requested-with') == 'XMLHttpRequest'


@login_required(login_url='connexion')
def creation_document(request):
    cat = request.POST.get('categorie') or request.GET.get('cat') or '01'
    if cat not in PREFIXES_CATEGORIES:
        cat = '01'

    if request.method != 'POST':
        return redirect(f"{reverse('liste_documents')}?action=nouveau&cat={cat}")

    donnees = request.POST.copy()
    if not donnees.get('numero'):
        chrono_defaut, _ = calculer_prochain_chrono(cat, timezone.now().year)
        donnees['numero'] = chrono_defaut

    form = FormulaireDocument(donnees, request.FILES)
    if form.is_valid():
        doc = form.save(commit=False)
        fichier_envoye = _traiter_fichier_upload(request, doc)
        if not fichier_envoye and not doc.code_controle:
            doc.generer_code()

        if not doc.texte_scan.strip():
            doc.texte_scan = f"FCE {doc.numero} {doc.titre} {doc.emetteur} {doc.destinataire} {doc.nom_fichier}".strip()

        doc.save()
        enregistrer_trace_operation(request, doc, "Création", f"Enregistrement du document {doc.numero}")

        if _est_requete_ajax(request):
            return JsonResponse({
                'success': True,
                'message': 'Document ajouté avec succès.',
                'id': doc.pk,
                'chrono': doc.numero,
            })
        messages.success(request, "Document ajouté avec succès.")
        return redirect('detail_document', pk=doc.pk)

    msg = "Veuillez vérifier les champs obligatoires du formulaire."
    if _est_requete_ajax(request):
        return JsonResponse({'success': False, 'message': msg}, status=400)
    messages.error(request, msg)
    return redirect(f"{reverse('liste_documents')}?action=nouveau&cat={cat}")


@login_required(login_url='connexion')
def modification_document(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if request.method != 'POST':
        return redirect(f"{reverse('liste_documents')}?action=modifier&pk={pk}")

    form = FormulaireDocument(request.POST, request.FILES, instance=document)
    if form.is_valid():
        doc = form.save(commit=False)
        _traiter_fichier_upload(request, doc)
        doc.save()
        enregistrer_trace_operation(request, doc, "Modification", f"Modification du document {doc.numero}")

        if _est_requete_ajax(request):
            return JsonResponse({
                'success': True,
                'message': 'Modifications enregistrées.',
                'id': doc.pk,
                'chrono': doc.numero,
                'titre': doc.titre,
            })
        messages.success(request, "Modifications enregistrées.")
        return redirect('detail_document', pk=document.pk)

    msg = "Veuillez vérifier les informations saisies."
    if _est_requete_ajax(request):
        return JsonResponse({'success': False, 'message': msg}, status=400)
    messages.error(request, msg)
    return redirect('detail_document', pk=document.pk)


@login_required(login_url='connexion')
def suppression_document(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if request.method == 'POST':
        chrono = document.numero
        titre = document.titre
        Historique.objects.filter(document=document).update(document=None)
        enregistrer_trace_operation(request, None, "Suppression", f"Suppression du document {chrono} ({titre})")
        document.delete()

        if _est_requete_ajax(request):
            return JsonResponse({'success': True, 'message': 'Document supprimé.'})
        messages.success(request, "Document supprimé.")
        return redirect('liste_documents')

    return render(request, 'confirmation_suppression.html', {'document': document})
