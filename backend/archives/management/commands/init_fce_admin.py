from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from archives.models import Document, Historique

class Command(BaseCommand):
    help = "Initialise le compte administrateur FCE (admin@fce.mg / admin2026)"

    def add_arguments(self, parser):
        parser.add_argument('--username', type=str, default='admin', help="Nom d'utilisateur administrateur")
        parser.add_argument('--password', type=str, default='admin2026', help="Mot de passe administrateur")
        parser.add_argument('--email', type=str, default='admin@fce.mg', help="Email administrateur")

    def handle(self, *args, **options):
        username = options['username']
        password = options['password']
        email = options['email']

        # 1. Création / Mise à jour du superutilisateur
        user, created = User.objects.get_or_create(username=username, defaults={'email': email})
        user.email = email
        user.set_password(password)
        user.is_staff = True
        user.is_superuser = True
        user.save()

        if created:
            self.stdout.write(self.style.SUCCESS(f"✓ Superutilisateur '{username}' créé avec succès !"))
        else:
            self.stdout.write(self.style.SUCCESS(f"✓ Mot de passe du superutilisateur '{username}' réinitialisé avec succès !"))

        self.stdout.write(self.style.NOTICE(f"Identifiants de connexion Django Admin :"))
        self.stdout.write(f"  • Nom d'utilisateur : {username}")
        self.stdout.write(f"  • Adresse email     : {email}")
        self.stdout.write(f"  • Mot de passe     : {password}")
        self.stdout.write(f"  • URL             : http://localhost:8000/admin/\n")
        self.stdout.write(self.style.SUCCESS("Base de données propre et prête pour l'archivage FCE."))
