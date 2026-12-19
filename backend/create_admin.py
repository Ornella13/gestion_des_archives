#!/usr/bin/env python
"""
Script autonome pour créer ou réinitialiser les comptes secrétaires FCE.
Conforme aux exigences strictes : AUCUNE donnée pré-remplie ou document fictif.
Usage : python create_admin.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gare_backend.settings')
django.setup()

from django.contrib.auth.models import User
from archives.models import Document, Historique

utilisateurs = [
    {
        'username': 'admin',
        'password': 'admin2026',
        'email': 'admin@fce.mg',
        'first_name': 'Administrateur',
        'last_name': 'FCE',
        'is_staff': True,
        'is_superuser': True,
        'role': 'Administrateur Système FCE'
    },
    {
        'username': 'secretaire1',
        'password': 'fce2026!',
        'email': 'ornellaclaudia0@gmail.com',
        'first_name': 'Claudia',
        'last_name': 'R.',
        'is_staff': True,
        'is_superuser': False,
        'role': 'Secrétaire Principale — Bureau d\'Ordre'
    },
    {
        'username': 'secretaire2',
        'password': 'fce2026!',
        'email': 'secretaire2@fce.mg',
        'first_name': 'Jean-Paul',
        'last_name': 'R.',
        'is_staff': True,
        'is_superuser': False,
        'role': 'Secrétaire Archiviste — Conservation'
    }
]

print("=" * 65)
print("INITIALISATION DES COMPTES SECRÉTAIRES FCE")
print("=" * 65)

for u_data in utilisateurs:
    u, created = User.objects.get_or_create(
        username=u_data['username'],
        defaults={'email': u_data['email']}
    )
    u.email = u_data['email']
    u.set_password(u_data['password'])
    u.first_name = u_data['first_name']
    u.last_name = u_data['last_name']
    u.is_staff = u_data['is_staff']
    u.is_superuser = u_data['is_superuser']
    u.save()
    statut = "CRÉÉ" if created else "RÉINITIALISÉ"
    print(f"✓ {u_data['role']} ({u_data['username']}) : {statut}")
    print(f"  • Adresse email : {u_data['email']}")
    print(f"  • Mot de passe : {u_data['password']}")

print("=" * 65)
print("BASE DE DONNÉES PRÊTE — AUCUNE DONNÉE PRÉ-REMPLIE")
print(f"Total documents : {Document.objects.count()} (aucun document pré-rempli)")
print(f"Total opérations dans l'historique : {Historique.objects.count()}")
print("=" * 65)
