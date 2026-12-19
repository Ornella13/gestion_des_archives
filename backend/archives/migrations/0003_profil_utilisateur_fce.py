# Generated for GARE FCE — Profil Utilisateur & Validation des Comptes
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('archives', '0002_admin_corbeille_validation'),
    ]

    operations = [
        migrations.CreateModel(
            name='ProfilUtilisateurFCE',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('statut_compte', models.CharField(
                    choices=[
                        ('en_attente', 'En attente de validation'),
                        ('approuve', 'Compte accepté'),
                        ('rejete', 'Demande rejetée'),
                    ],
                    db_column='statut_compte',
                    default='en_attente',
                    max_length=20,
                    verbose_name='Statut de validation du compte',
                )),
                ('service', models.CharField(
                    blank=True,
                    db_column='service',
                    default='Secrétariat FCE',
                    max_length=120,
                    verbose_name='Service ou bureau',
                )),
                ('motif_rejet', models.CharField(
                    blank=True,
                    db_column='motif_rejet',
                    default='',
                    max_length=255,
                    verbose_name='Motif éventuel du rejet',
                )),
                ('date_demande', models.DateTimeField(
                    auto_now_add=True,
                    db_column='date_demande',
                    verbose_name='Date de la demande',
                )),
                ('date_validation', models.DateTimeField(
                    blank=True,
                    db_column='date_validation',
                    null=True,
                    verbose_name='Date de décision administrateur',
                )),
                ('valide_par', models.CharField(
                    blank=True,
                    db_column='valide_par',
                    default='',
                    max_length=100,
                    verbose_name='Décision prise par',
                )),
                ('utilisateur', models.OneToOneField(
                    db_column='utilisateur_id',
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='profil_fce',
                    to=settings.AUTH_USER_MODEL,
                    verbose_name='Compte utilisateur Django',
                )),
            ],
            options={
                'verbose_name': 'Profil Utilisateur FCE',
                'verbose_name_plural': 'Profils Utilisateurs FCE',
                'db_table': 'profil_utilisateur_fce',
                'ordering': ['-date_demande'],
            },
        ),
    ]
