from datetime import datetime, time
import re
from django.db.models import Q
from django.shortcuts import render
from django.utils import timezone

from ..models import Document, Historique, ProfilUtilisateur
from ..service_ocr import verifier_integrite_fichier
from .utils import admin_requis, assurer_table_profil_utilisateur


def _type_action(action):
    a = (action or '').lower()
    if "suppr" in a or "rejet" in a or "désactiv" in a:
        return "SUPPRESSION"
    if "créat" in a or "dépôt" in a:
        return "DEPOT"
    if "valid" in a or "activ" in a:
        return "VISA"
    if "télécharg" in a:
        return "TELECHARGEMENT"
    if "inscription" in a or "compte" in a:
        return "COMPTE"
    return "SECURITE"


@admin_requis
def admin_historique_operations(request):
    assurer_table_profil_utilisateur()
    filtre_action = (request.GET.get('action') or 'TOUS').strip()
    date_debut = (request.GET.get('date_debut') or '').strip()
    date_fin = (request.GET.get('date_fin') or '').strip()

    tous_docs = list(Document.objects.all().order_by('-date_ajout'))
    total_docs = len(tous_docs)
    docs_avec_sha256 = sum(1 for d in tous_docs if d.code_controle and len(d.code_controle.strip()) == 64)

    resultat_verification = None
    if request.method == 'POST' and request.POST.get('verifier_tout') == '1':
        nb_intacts = 0
        nb_sans_fichier = 0
        anomalies = []

        for d in tous_docs:
            has_db_file = bool(d.fichier and d.fichier.name)
            if not has_db_file:
                nb_sans_fichier += 1
                continue

            if not d.fichier.storage.exists(d.fichier.name):
                anomalies.append({
                    'pk': d.pk,
                    'numero': d.numero,
                    'titre': d.titre,
                    'motif': 'Fichier introuvable sur le disque',
                })
                continue

            etat = verifier_integrite_fichier(d.fichier.path, d.code_controle)
            if etat == 'valide':
                nb_intacts += 1
            elif etat == 'modifie':
                anomalies.append({
                    'pk': d.pk,
                    'numero': d.numero,
                    'titre': d.titre,
                    'motif': 'Fichier modifié sur le disque',
                })
            else:
                anomalies.append({
                    'pk': d.pk,
                    'numero': d.numero,
                    'titre': d.titre,
                    'motif': 'Empreinte de protection manquante',
                })

        resultat_verification = {
            'nb_intacts': nb_intacts,
            'nb_sans_fichier': nb_sans_fichier,
            'nb_controles': nb_intacts + len(anomalies),
            'anomalies': anomalies,
            'date_heure': timezone.localtime(timezone.now()).strftime("%d/%m/%Y à %H:%M:%S"),
        }

    qs = Historique.objects.select_related('document').order_by('-date_heure')
    if filtre_action and filtre_action != 'TOUS':
        if filtre_action == 'Comptes':
            qs = qs.filter(Q(action__icontains='compte') | Q(action__icontains='inscription'))
        else:
            qs = qs.filter(action__icontains=filtre_action)

    tz = timezone.get_current_timezone()
    if date_debut:
        try:
            d_deb = datetime.strptime(date_debut, '%Y-%m-%d').date()
            qs = qs.filter(date_heure__gte=timezone.make_aware(datetime.combine(d_deb, time.min), tz))
        except ValueError:
            date_debut = ''

    if date_fin:
        try:
            d_fin = datetime.strptime(date_fin, '%Y-%m-%d').date()
            qs = qs.filter(date_heure__lte=timezone.make_aware(datetime.combine(d_fin, time.max), tz))
        except ValueError:
            date_fin = ''

    audit_events = []
    for entry in qs[:150]:
        doc = entry.document
        sha_val = doc.code_controle if (doc and doc.code_controle and len(doc.code_controle.strip()) == 64) else ""
        chrono = doc.numero if doc else ""
        if not chrono and entry.details:
            m = re.search(r'FCE/[A-Z0-9/\-]+', entry.details)
            if m:
                chrono = m.group(0)

        audit_events.append({
            "time": timezone.localtime(entry.date_heure).strftime("%d/%m/%Y %H:%M:%S") if entry.date_heure else "",
            "action": (entry.action or '').upper(),
            "type": _type_action(entry.action),
            "chrono": chrono or "SYSTÈME",
            "doc_pk": doc.pk if doc else None,
            "actor": entry.utilisateur or "Secrétaire FCE",
            "details": entry.details or entry.action,
            "sha256": sha_val,
        })

    dernier_controle = timezone.localtime(timezone.now()).strftime("%d/%m/%Y à %H:%M") if total_docs else "Aucun document"

    return render(request, 'admin_fce/historique.html', {
        'total_docs': total_docs,
        'docs_avec_sha256': docs_avec_sha256,
        'total_events': Historique.objects.count(),
        'total_visas': Historique.objects.filter(Q(action__icontains='valid') | Q(action__icontains='activ')).count(),
        'dernier_controle_integrite': dernier_controle,
        'resultat_verification': resultat_verification,
        'audit_events': audit_events,
        'filtre_action': filtre_action,
        'date_debut': date_debut,
        'date_fin': date_fin,
        'nb_en_attente': ProfilUtilisateur.objects.filter(statut='en_attente', utilisateur__is_superuser=False).count(),
    })
