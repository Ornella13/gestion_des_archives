from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from ..models import Historique, ProfilUtilisateur
from ..notifications import notifier_admins_nouvelle_inscription
from .utils import (
    assurer_comptes_par_defaut,
    assurer_table_profil_utilisateur,
    enregistrer_trace_operation,
    obtenir_statut_profil,
)


def connexion_vue(request):
    if request.user.is_authenticated:
        return redirect('admin_tableau_de_bord' if request.user.is_superuser else 'tableau_de_bord')

    list(messages.get_messages(request))
    next_url = request.GET.get('next') or request.POST.get('next') or ''
    deconnexion_reussie = request.GET.get('deconnexion') == '1'
    mode_inscription = request.GET.get('mode') == 'inscription'
    erreur = None
    email_saisi = ""

    if request.method == 'POST':
        email_saisi = (request.POST.get('email') or '').strip()
        mot_de_passe = request.POST.get('mot_de_passe') or ''

        if not email_saisi or not mot_de_passe:
            erreur = "Veuillez saisir votre email et votre mot de passe."
        else:
            assurer_comptes_par_defaut()
            user = User.objects.filter(Q(email__iexact=email_saisi) | Q(username__iexact=email_saisi)).first()

            if user is None:
                erreur = "Aucun compte trouvé avec cet email."
            elif not user.check_password(mot_de_passe):
                erreur = "Mot de passe incorrect."
            elif not user.is_active or obtenir_statut_profil(user) in ('en_attente', 'rejete'):
                statut = obtenir_statut_profil(user)
                if statut == 'en_attente':
                    erreur = "Votre compte est en attente de validation par l'administrateur."
                elif statut == 'rejete':
                    motif = getattr(getattr(user, 'profil', None), 'motif_refus', '').strip()
                    erreur = "Votre demande a été rejetée par l'administrateur." + (f" Motif : {motif}" if motif else "")
                else:
                    erreur = "Ce compte est désactivé."
            else:
                auth_login(request, user)
                enregistrer_trace_operation(
                    request, None, "Connexion",
                    f"Connexion de {user.get_full_name() or user.username}"
                )
                messages.success(request, f"Bienvenue, {user.get_full_name() or user.username}.")
                if user.is_superuser:
                    return redirect(next_url if next_url.startswith('/administration') else 'admin_tableau_de_bord')
                return redirect(next_url if next_url and not next_url.startswith('/administration') else 'tableau_de_bord')

    return render(request, 'connexion.html', {
        'next': next_url,
        'error': erreur,
        'succes_inscription': None,
        'email_saisi': email_saisi,
        'deconnexion_reussie': deconnexion_reussie,
        'mode_inscription': mode_inscription,
    })


def inscription_vue(request):
    if request.user.is_authenticated:
        return redirect('admin_tableau_de_bord' if request.user.is_superuser else 'tableau_de_bord')

    assurer_table_profil_utilisateur()
    erreur = None
    valeurs = {'nom': '', 'email': '', 'service': 'Secrétariat FCE'}

    if request.method == 'POST':
        nom = (request.POST.get('nom') or '').strip()
        email = (request.POST.get('email') or '').strip().lower()
        service = (request.POST.get('service') or 'Secrétariat FCE').strip()
        mot_de_passe = request.POST.get('mot_de_passe') or ''
        confirmation = request.POST.get('confirmation_mot_de_passe') or ''
        valeurs = {'nom': nom, 'email': email, 'service': service}

        if not nom or not email or not mot_de_passe:
            erreur = "Veuillez remplir tous les champs obligatoires."
        elif '@' not in email or '.' not in email:
            erreur = "Adresse email invalide."
        elif len(mot_de_passe) < 6:
            erreur = "Le mot de passe doit contenir au moins 6 caractères."
        elif mot_de_passe != confirmation:
            erreur = "Les mots de passe ne correspondent pas."
        elif User.objects.filter(Q(username__iexact=email) | Q(email__iexact=email)).exists():
            erreur = "Un compte existe déjà avec cet email."
        else:
            parties = nom.split(' ', 1)
            user = User.objects.create_user(
                username=email,
                email=email,
                password=mot_de_passe,
                first_name=parties[0],
                last_name=parties[1] if len(parties) > 1 else '',
                is_active=False,
            )
            ProfilUtilisateur.objects.create(utilisateur=user, statut='en_attente', service=service)
            Historique.objects.create(
                document=None,
                action="Inscription",
                utilisateur=nom,
                details=f"Demande de compte créée pour {nom} ({email})",
                statut="succes",
                date_heure=timezone.now(),
            )
            notifier_admins_nouvelle_inscription(request, user, service)
            return render(request, 'connexion.html', {
                'succes_inscription': f"Votre demande pour {email} a été envoyée. Elle doit être validée par l'administrateur.",
                'email_saisi': email,
                'mode_inscription': False,
            })

    return render(request, 'connexion.html', {
        'error': erreur,
        'mode_inscription': True,
        'valeurs_inscription': valeurs,
    })


def deconnexion_vue(request):
    list(messages.get_messages(request))
    auth_logout(request)
    return redirect(f"{reverse('connexion')}?deconnexion=1")
