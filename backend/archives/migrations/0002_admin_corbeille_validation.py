# Generated for GARE FCE — Admin Corbeille & Validation des Suppressions/Modifications
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('archives', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='documentarchive',
            name='statut_validation',
            field=models.CharField(
                choices=[('actif', 'Actif'), ('en_corbeille', 'En corbeille')],
                db_column='statut_validation',
                default='actif',
                max_length=20,
                verbose_name='Statut de validation Admin',
            ),
        ),
        migrations.AddField(
            model_name='documentarchive',
            name='demande_par',
            field=models.CharField(
                blank=True,
                db_column='demande_par',
                default='',
                max_length=100,
                verbose_name='Secrétaire ayant demandé la mise en corbeille',
            ),
        ),
        migrations.AddField(
            model_name='documentarchive',
            name='date_demande_validation',
            field=models.DateTimeField(
                blank=True,
                db_column='date_demande_validation',
                null=True,
                verbose_name='Date de mise en corbeille / demande',
            ),
        ),
        migrations.AddField(
            model_name='documentarchive',
            name='motif_demande',
            field=models.CharField(
                blank=True,
                db_column='motif_demande',
                default='',
                max_length=255,
                verbose_name='Motif de la demande',
            ),
        ),
        migrations.AddField(
            model_name='documentarchive',
            name='modification_proposee',
            field=models.JSONField(
                blank=True,
                db_column='modification_proposee',
                null=True,
                verbose_name='Modifications proposées en attente de validation',
            ),
        ),
    ]
