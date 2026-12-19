from django.contrib.auth.models import User
from django.shortcuts import render

from ..models import Document, Historique
from .tableau_de_bord import construire_stats_histogramme
from .utils import admin_requis, assurer_table_profil_utilisateur


def _lister_utilisateurs():
    assurer_table_profil_utilisateur()
    liste = []
    for u in User.objects.select_related('profil').all().order_by('-date_joined'):
        profil = getattr(u, 'profil', None)
        statut = profil.statut if profil else ('approuve' if u.is_active else 'en_attente')
        service = profil.service if profil else ('Administration' if u.is_superuser else 'Secrétariat FCE')
        liste.append({
            'id': u.id,
            'username': u.username,
            'nom_complet': u.get_full_name() or u.username,
            'email': u.email or u.username,
            'service': service,
            'role_libelle': 'Administrateur' if u.is_superuser else 'Secrétaire',
            'est_admin': u.is_superuser,
            'est_actif': u.is_active,
            'statut_compte': statut,
            'motif_rejet': profil.motif_refus if profil else '',
            'date_inscription': u.date_joined,
        })
    return liste


@admin_requis
def admin_tableau_de_bord(request):
    utilisateurs = _lister_utilisateurs()
    non_admin = [u for u in utilisateurs if not u['est_admin']]
    en_attente = [u for u in non_admin if u['statut_compte'] == 'en_attente']

    stats_histogramme = construire_stats_histogramme(
        request.GET.get('annee'),
        request.GET.get('vue_stats'),
    )

    return render(request, 'admin_fce/tableau_de_bord.html', {
        'nb_en_attente': len(en_attente),
        'nb_actifs': sum(1 for u in non_admin if u['statut_compte'] == 'approuve' and u['est_actif']),
        'nb_rejetes': sum(1 for u in non_admin if u['statut_compte'] == 'rejete'),
        'total_utilisateurs': len(non_admin),
        'total_docs': Document.objects.count(),
        'total_operations': Historique.objects.count(),
        'demandes_en_attente': en_attente[:5],
        'dernieres_operations': Historique.objects.select_related('document').order_by('-date_heure')[:6],
        'stats_histogramme': stats_histogramme,
    })


@admin_requis
def admin_demandes_inscription(request):
    filtre_statut = (request.GET.get('statut') or 'en_attente').strip()
    recherche = (request.GET.get('q') or '').strip()

    demandes = [u for u in _lister_utilisateurs() if not u['est_admin'] and u['statut_compte'] in ('en_attente', 'rejete')]
    nb_en_attente = sum(1 for u in demandes if u['statut_compte'] == 'en_attente')
    nb_rejetes = sum(1 for u in demandes if u['statut_compte'] == 'rejete')

    if filtre_statut == 'en_attente':
        liste = [u for u in demandes if u['statut_compte'] == 'en_attente']
    elif filtre_statut == 'rejetes':
        liste = [u for u in demandes if u['statut_compte'] == 'rejete']
    else:
        liste = demandes

    if recherche:
        q = recherche.lower()
        liste = [u for u in liste if q in u['nom_complet'].lower() or q in u['email'].lower() or q in u['service'].lower()]

    return render(request, 'admin_fce/inscriptions.html', {
        'utilisateurs': liste,
        'filtre_statut': filtre_statut,
        'recherche': recherche,
        'nb_en_attente': nb_en_attente,
        'nb_rejetes': nb_rejetes,
        'nb_tous': len(demandes),
    })


@admin_requis
def admin_gestion_utilisateurs(request):
    filtre_statut = (request.GET.get('statut') or 'actifs').strip()
    recherche = (request.GET.get('q') or '').strip()

    tous = _lister_utilisateurs()
    non_admin = [u for u in tous if not u['est_admin']]
    valides = [u for u in tous if u['statut_compte'] == 'approuve']
    valides_non_admin = [u for u in valides if not u['est_admin']]

    if filtre_statut == 'actifs':
        liste = [u for u in valides if u['est_actif']]
    elif filtre_statut == 'desactives':
        liste = [u for u in valides_non_admin if not u['est_actif']]
    else:
        liste = valides

    if recherche:
        q = recherche.lower()
        liste = [u for u in liste if q in u['nom_complet'].lower() or q in u['email'].lower() or q in u['service'].lower()]

    return render(request, 'admin_fce/utilisateurs.html', {
        'utilisateurs': liste,
        'filtre_statut': filtre_statut,
        'recherche': recherche,
        'nb_en_attente': sum(1 for u in non_admin if u['statut_compte'] == 'en_attente'),
        'nb_actifs': sum(1 for u in valides_non_admin if u['est_actif']),
        'nb_desactives': sum(1 for u in valides_non_admin if not u['est_actif']),
        'nb_tous': len(valides),
    })
