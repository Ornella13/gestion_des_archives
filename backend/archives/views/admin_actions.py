from django.contrib import messages
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone

from ..models import ProfilUtilisateur
from ..notifications import (
    notifier_utilisateur_compte_accepte,
    notifier_utilisateur_compte_rejete,
)
from .utils import (
    _supprimer_sessions_utilisateur,
    admin_requis,
    assurer_table_profil_utilisateur,
    determiner_acteur_requete,
    enregistrer_trace_operation,
)


def _rediriger_admin(request, vue_defaut):
    next_url = request.POST.get('next') or ''
    if next_url.startswith('/administration'):
        return redirect(next_url)
    return redirect(vue_defaut)


def _maj_profil(request, cible, statut, motif=''):
    profil, _ = ProfilUtilisateur.objects.get_or_create(utilisateur=cible)
    profil.statut = statut
    profil.motif_refus = motif
    profil.date_validation = timezone.now()
    profil.valide_par = determiner_acteur_requete(request)
    profil.save()


@admin_requis
def admin_accepter_utilisateur(request, user_id):
    if request.method != 'POST':
        return redirect('admin_demandes_inscription')

    assurer_table_profil_utilisateur()
    cible = get_object_or_404(User, pk=user_id)
    if cible.is_superuser:
        messages.error(request, "Ce compte administrateur est déjà actif.")
        return redirect('admin_demandes_inscription')

    cible.is_active = True
    cible.save(update_fields=['is_active'])
    _maj_profil(request, cible, 'approuve')
    enregistrer_trace_operation(request, None, "Validation compte", f"Compte accepté pour {cible.get_full_name() or cible.email}")
    notifier_utilisateur_compte_accepte(request, cible)
    messages.success(request, f"Le compte de {cible.get_full_name() or cible.email} a été accepté.")
    return _rediriger_admin(request, 'admin_demandes_inscription')


@admin_requis
def admin_rejeter_utilisateur(request, user_id):
    if request.method != 'POST':
        return redirect('admin_demandes_inscription')

    assurer_table_profil_utilisateur()
    cible = get_object_or_404(User, pk=user_id)
    if cible.pk == request.user.pk or cible.is_superuser:
        messages.error(request, "Impossible de rejeter un compte administrateur.")
        return redirect('admin_demandes_inscription')

    motif = (request.POST.get('motif') or '').strip()
    cible.is_active = False
    cible.save(update_fields=['is_active'])
    _maj_profil(request, cible, 'rejete', motif)
    _supprimer_sessions_utilisateur(cible)

    details = f"Demande rejetée pour {cible.get_full_name() or cible.email}" + (f" ({motif})" if motif else "")
    enregistrer_trace_operation(request, None, "Rejet compte", details)
    messages.success(request, f"La demande de {cible.get_full_name() or cible.email} a été rejetée.")
    return _rediriger_admin(request, 'admin_demandes_inscription')


@admin_requis
def admin_activer_utilisateur(request, user_id):
    if request.method != 'POST':
        return redirect('admin_gestion_utilisateurs')

    assurer_table_profil_utilisateur()
    cible = get_object_or_404(User, pk=user_id)
    if cible.is_superuser:
        messages.error(request, "Ce compte administrateur est déjà actif.")
        return redirect('admin_gestion_utilisateurs')

    cible.is_active = True
    cible.save(update_fields=['is_active'])
    _maj_profil(request, cible, 'approuve')
    enregistrer_trace_operation(request, None, "Activation compte", f"Compte activé pour {cible.get_full_name() or cible.email}")
    messages.success(request, f"Le compte de {cible.get_full_name() or cible.email} a été activé.")
    return _rediriger_admin(request, 'admin_gestion_utilisateurs')


@admin_requis
def admin_desactiver_utilisateur(request, user_id):
    if request.method != 'POST':
        return redirect('admin_gestion_utilisateurs')

    assurer_table_profil_utilisateur()
    cible = get_object_or_404(User, pk=user_id)
    if cible.pk == request.user.pk or cible.is_superuser:
        messages.error(request, "Impossible de désactiver un compte administrateur.")
        return redirect('admin_gestion_utilisateurs')

    cible.is_active = False
    cible.save(update_fields=['is_active'])
    profil, _ = ProfilUtilisateur.objects.get_or_create(utilisateur=cible)
    statut_cible = 'rejete' if profil.statut == 'rejete' else 'approuve'
    _maj_profil(request, cible, statut_cible, profil.motif_refus or '')
    _supprimer_sessions_utilisateur(cible)

    enregistrer_trace_operation(request, None, "Désactivation compte", f"Compte désactivé pour {cible.get_full_name() or cible.email}")
    messages.success(request, f"Le compte de {cible.get_full_name() or cible.email} a été désactivé.")
    return _rediriger_admin(request, 'admin_gestion_utilisateurs')


@admin_requis
def admin_supprimer_utilisateur(request, user_id):
    if request.method != 'POST':
        return redirect('admin_gestion_utilisateurs')

    assurer_table_profil_utilisateur()
    cible = get_object_or_404(User, pk=user_id)
    if cible.pk == request.user.pk or cible.is_superuser:
        messages.error(request, "Impossible de supprimer un compte administrateur.")
        return redirect('admin_gestion_utilisateurs')

    nom = cible.get_full_name() or cible.username
    email = cible.email or cible.username
    _supprimer_sessions_utilisateur(cible)
    enregistrer_trace_operation(request, None, "Suppression compte", f"Compte supprimé : {nom} ({email})")
    cible.delete()

    messages.success(request, f"Le compte de {nom} a été supprimé.")
    return _rediriger_admin(request, 'admin_gestion_utilisateurs')
