from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('archives', '0003_profil_utilisateur_fce'),
    ]

    operations = [
        migrations.AlterField(
            model_name='journalaudit',
            name='document',
            field=models.ForeignKey(
                blank=True,
                db_column='document_id',
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='historique_operations',
                to='archives.documentarchive',
                verbose_name="Document d'Archive Associé",
            ),
        ),
        migrations.RemoveField(model_name='documentarchive', name='type_document'),
        migrations.RemoveField(model_name='documentarchive', name='date_reception'),
        migrations.RemoveField(model_name='documentarchive', name='nom_signataire'),
        migrations.RemoveField(model_name='documentarchive', name='role_signataire'),
        migrations.RemoveField(model_name='documentarchive', name='taille_fichier'),
        migrations.RemoveField(model_name='documentarchive', name='agent_archiviste'),
        migrations.RemoveField(model_name='documentarchive', name='statut_validation'),
        migrations.RemoveField(model_name='documentarchive', name='demande_par'),
        migrations.RemoveField(model_name='documentarchive', name='date_demande_validation'),
        migrations.RemoveField(model_name='documentarchive', name='motif_demande'),
        migrations.RemoveField(model_name='documentarchive', name='modification_proposee'),

        migrations.RenameModel(old_name='DocumentArchive', new_name='Document'),
        migrations.AlterModelTable(name='document', table='documents'),
        migrations.AlterModelOptions(
            name='document',
            options={'ordering': ['-date_ajout'], 'verbose_name': 'Document', 'verbose_name_plural': 'Documents'},
        ),

        migrations.RenameField(model_name='document', old_name='numero_chrono', new_name='numero'),
        migrations.RenameField(model_name='document', old_name='date_acte', new_name='date_doc'),
        migrations.RenameField(model_name='document', old_name='service_emetteur', new_name='emetteur'),
        migrations.RenameField(model_name='document', old_name='fichier_numerise', new_name='fichier'),
        migrations.RenameField(model_name='document', old_name='texte_integral_ocr', new_name='texte_scan'),
        migrations.RenameField(model_name='document', old_name='empreinte_sha256', new_name='code_controle'),
        migrations.RenameField(model_name='document', old_name='date_enregistrement', new_name='date_ajout'),
        migrations.RenameField(model_name='document', old_name='date_modification', new_name='date_modif'),

        migrations.AlterField(
            model_name='document',
            name='numero',
            field=models.CharField(max_length=60, unique=True, verbose_name='Numéro'),
        ),
        migrations.AlterField(
            model_name='document',
            name='titre',
            field=models.CharField(max_length=255, verbose_name='Objet'),
        ),
        migrations.AlterField(
            model_name='document',
            name='categorie',
            field=models.CharField(
                choices=[
                    ('01', '01 — Décision (FCE/DIR/DEC)'),
                    ('02', '02 — Note de service (FCE/DIR/NS)'),
                    ('03', '03 — Chrono interne (FCE/DIR/INT)'),
                    ('04', '04 — Chrono externe (FCE/DIR/EXT)'),
                    ('05', '05 — Procès-verbal (FCE/DIR/PV)'),
                ],
                default='01',
                max_length=2,
                verbose_name='Catégorie',
            ),
        ),
        migrations.AlterField(
            model_name='document',
            name='date_doc',
            field=models.DateField(default=django.utils.timezone.now, verbose_name='Date du document'),
        ),
        migrations.AlterField(
            model_name='document',
            name='emetteur',
            field=models.CharField(default='Direction Générale', max_length=120, verbose_name='Service émetteur'),
        ),
        migrations.AlterField(
            model_name='document',
            name='destinataire',
            field=models.CharField(blank=True, default='', max_length=120, verbose_name='Destinataire'),
        ),
        migrations.AlterField(
            model_name='document',
            name='fichier',
            field=models.FileField(blank=True, null=True, upload_to='scans/%Y/%m/', verbose_name='Fichier scanné'),
        ),
        migrations.AlterField(
            model_name='document',
            name='nom_fichier',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='Nom du fichier'),
        ),
        migrations.AlterField(
            model_name='document',
            name='texte_scan',
            field=models.TextField(blank=True, default='', verbose_name='Texte extrait'),
        ),
        migrations.AlterField(
            model_name='document',
            name='code_controle',
            field=models.CharField(blank=True, default='', max_length=64, verbose_name='Code de vérification'),
        ),
        migrations.AlterField(
            model_name='document',
            name='date_ajout',
            field=models.DateTimeField(auto_now_add=True, verbose_name="Date d'enregistrement"),
        ),
        migrations.AlterField(
            model_name='document',
            name='date_modif',
            field=models.DateTimeField(auto_now=True, verbose_name='Date de modification'),
        ),

        migrations.RenameModel(old_name='JournalAudit', new_name='Historique'),
        migrations.AlterModelTable(name='historique', table='historique'),
        migrations.AlterModelOptions(
            name='historique',
            options={'ordering': ['-date_heure'], 'verbose_name': 'Historique', 'verbose_name_plural': 'Historiques'},
        ),
        migrations.AlterField(
            model_name='historique',
            name='document',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='historiques',
                to='archives.document',
                verbose_name='Document',
            ),
        ),
        migrations.AlterField(
            model_name='historique',
            name='action',
            field=models.CharField(max_length=80, verbose_name='Action'),
        ),
        migrations.AlterField(
            model_name='historique',
            name='utilisateur',
            field=models.CharField(max_length=100, verbose_name='Utilisateur'),
        ),
        migrations.AlterField(
            model_name='historique',
            name='details',
            field=models.CharField(max_length=255, verbose_name='Détails'),
        ),
        migrations.AlterField(
            model_name='historique',
            name='statut',
            field=models.CharField(default='succes', max_length=20, verbose_name='Statut'),
        ),
        migrations.AlterField(
            model_name='historique',
            name='date_heure',
            field=models.DateTimeField(default=django.utils.timezone.now, verbose_name='Date et heure'),
        ),

        migrations.RenameModel(old_name='ProfilUtilisateurFCE', new_name='ProfilUtilisateur'),
        migrations.AlterModelTable(name='profilutilisateur', table='profil_utilisateur'),
        migrations.AlterModelOptions(
            name='profilutilisateur',
            options={'ordering': ['-date_demande'], 'verbose_name': 'Profil utilisateur', 'verbose_name_plural': 'Profils utilisateurs'},
        ),
        migrations.RenameField(model_name='profilutilisateur', old_name='statut_compte', new_name='statut'),
        migrations.RenameField(model_name='profilutilisateur', old_name='motif_rejet', new_name='motif_refus'),
        migrations.AlterField(
            model_name='profilutilisateur',
            name='utilisateur',
            field=models.OneToOneField(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='profil',
                to=settings.AUTH_USER_MODEL,
                verbose_name='Utilisateur',
            ),
        ),
        migrations.AlterField(
            model_name='profilutilisateur',
            name='statut',
            field=models.CharField(
                choices=[('en_attente', 'En attente'), ('approuve', 'Accepté'), ('rejete', 'Refusé')],
                default='en_attente',
                max_length=20,
                verbose_name='Statut',
            ),
        ),
        migrations.AlterField(
            model_name='profilutilisateur',
            name='service',
            field=models.CharField(blank=True, default='Secrétariat FCE', max_length=120, verbose_name='Service'),
        ),
        migrations.AlterField(
            model_name='profilutilisateur',
            name='motif_refus',
            field=models.CharField(blank=True, default='', max_length=255, verbose_name='Motif du refus'),
        ),
        migrations.AlterField(
            model_name='profilutilisateur',
            name='date_demande',
            field=models.DateTimeField(auto_now_add=True, verbose_name='Date de demande'),
        ),
        migrations.AlterField(
            model_name='profilutilisateur',
            name='date_validation',
            field=models.DateTimeField(blank=True, null=True, verbose_name='Date de validation'),
        ),
        migrations.AlterField(
            model_name='profilutilisateur',
            name='valide_par',
            field=models.CharField(blank=True, default='', max_length=100, verbose_name='Validé par'),
        ),
    ]
