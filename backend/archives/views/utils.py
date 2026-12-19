from functools import wraps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.db import connection
from django.db.migrations.recorder import MigrationRecorder
from django.shortcuts import redirect
from django.utils import timezone

from ..models import Document, Historique, ProfilUtilisateur

_tables_verifiees = False


def determiner_acteur_requete(request):
    if request.user.is_authenticated:
        return request.user.get_full_name() or request.user.username
    return "Secrétaire FCE"


def _verifier_tables_bdd():
    global _tables_verifiees
    if _tables_verifiees:
        return
    try:
        modeles = (Document, Historique, ProfilUtilisateur)
        with connection.cursor() as cursor:
            tables = connection.introspection.table_names(cursor)

        if any(m._meta.db_table not in tables for m in modeles):
            mig_0004 = False
            if 'django_migrations' in tables:
                mig_0004 = MigrationRecorder.Migration.objects.filter(
                    app='archives',
                    name='0004_journal_audit_set_null',
                ).exists()
            if not mig_0004:
                if ProfilUtilisateur._meta.db_table in tables and Historique._meta.db_table not in tables:
                    with connection.cursor() as cursor:
                        cursor.execute("DROP TABLE IF EXISTS profil_utilisateur CASCADE;")
                try:
                    call_command('migrate', interactive=False, verbosity=0)
                except Exception:
                    pass

            with connection.cursor() as cursor:
                tables = connection.introspection.table_names(cursor)
            for modele in modeles:
                if modele._meta.db_table not in tables:
                    with connection.schema_editor() as schema_editor:
                        schema_editor.create_model(modele)

        with connection.cursor() as cursor:
            tables = connection.introspection.table_names(cursor)
        if all(m._meta.db_table in tables for m in modeles):
            _tables_verifiees = True
    except Exception:
        pass


def enregistrer_trace_operation(request, document, action, details=""):
    _verifier_tables_bdd()
    acteur = determiner_acteur_requete(request)
    return Historique.objects.create(
        document=document,
        action=(action or "")[:80],
        utilisateur=(acteur or "Secrétaire FCE")[:100],
        details=(details or action)[:255],
        statut="succes",
        date_heure=timezone.now(),
    )


def assurer_table_profil_utilisateur():
    _verifier_tables_bdd()
    try:
        for u in User.objects.all():
            statut = 'approuve' if u.is_active else 'en_attente'
            service = 'Administration' if u.is_superuser else 'Secrétariat FCE'
            ProfilUtilisateur.objects.get_or_create(
                utilisateur=u,
                defaults={'statut': statut, 'service': service},
            )
    except Exception:
        pass


def obtenir_statut_profil(user):
    profil = getattr(user, 'profil', None)
    if profil:
        return profil.statut
    return 'approuve' if user.is_active else 'en_attente'


def _supprimer_sessions_utilisateur(user):
    uid = str(user.pk)
    for session in Session.objects.filter(expire_date__gte=timezone.now()):
        if str(session.get_decoded().get('_auth_user_id', '')) == uid:
            session.delete()


def admin_requis(view_func):
    @wraps(view_func)
    @login_required(login_url='connexion')
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_superuser:
            messages.error(request, "Accès réservé à l'administrateur.")
            return redirect('tableau_de_bord')
        return view_func(request, *args, **kwargs)
    return _wrapped


def assurer_comptes_par_defaut():
    assurer_table_profil_utilisateur()
    if User.objects.filter(is_superuser=True).exists():
        return
    comptes = [
        ('secretaire1', 'ornellaclaudia0@gmail.com', 'fce2026!', 'Claudia', 'R.', False, "Bureau d'Ordre FCE"),
        ('secretaire2', 'secretaire2@fce.mg', 'fce2026!', 'Jean-Paul', 'R.', False, 'Conservation Archives FCE'),
        ('admin', 'admin@fce.mg', 'admin2026', 'Administrateur', 'FCE', True, 'Direction / Administration'),
    ]
    for uname, uemail, upass, ufirst, ulast, is_sup, serv in comptes:
        u = User.objects.filter(email__iexact=uemail).first()
        if not u:
            username_cible = f"{uname}_fce" if User.objects.filter(username__iexact=uname).exists() else uname
            u = User.objects.create_user(
                username=username_cible,
                email=uemail,
                password=upass,
                first_name=ufirst,
                last_name=ulast,
                is_staff=True,
                is_superuser=is_sup,
                is_active=True,
            )
        elif is_sup and (not u.is_active or not u.is_staff or not u.is_superuser):
            u.is_active = True
            u.is_staff = True
            u.is_superuser = True
            u.save()

        ProfilUtilisateur.objects.get_or_create(
            utilisateur=u,
            defaults={'statut': 'approuve', 'service': serv},
        )
