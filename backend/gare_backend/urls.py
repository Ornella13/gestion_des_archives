from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from archives.views import (
    tableau_de_bord,
    liste_documents,
    creation_document,
    detail_document,
    modification_document,
    suppression_document,
    journal_audit,
    recherche_ocr,
    apercu_fichier,
    telechargement_original,
    sauvegarder_ocr,
    retraiter_ocr,
    icone_favori,
    logo_fce,
    connexion_vue,
    inscription_vue,
    deconnexion_vue,
    admin_tableau_de_bord,
    admin_demandes_inscription,
    admin_gestion_utilisateurs,
    admin_accepter_utilisateur,
    admin_rejeter_utilisateur,
    admin_activer_utilisateur,
    admin_desactiver_utilisateur,
    admin_supprimer_utilisateur,
    admin_historique_operations,
    api_prochain_chrono,
)

admin.site.site_header = "GARE — Système d'Archivage FCE"
admin.site.site_title = "GARE FCE Admin"
admin.site.index_title = "Gestion des Actes et Décisions FCE"

urlpatterns = [
    path('favicon.ico', icone_favori, name='icone_favori'),
    path('logo-fce/', logo_fce, name='logo_fce'),

    path('connexion/', connexion_vue, name='connexion'),
    path('inscription/', inscription_vue, name='inscription'),
    path('deconnexion/', deconnexion_vue, name='deconnexion'),

    path('administration/', admin_tableau_de_bord, name='admin_tableau_de_bord'),
    path('administration/inscriptions/', admin_demandes_inscription, name='admin_demandes_inscription'),
    path('administration/utilisateurs/', admin_gestion_utilisateurs, name='admin_gestion_utilisateurs'),
    path('administration/utilisateurs/<int:user_id>/accepter/', admin_accepter_utilisateur, name='admin_accepter_utilisateur'),
    path('administration/utilisateurs/<int:user_id>/rejeter/', admin_rejeter_utilisateur, name='admin_rejeter_utilisateur'),
    path('administration/utilisateurs/<int:user_id>/activer/', admin_activer_utilisateur, name='admin_activer_utilisateur'),
    path('administration/utilisateurs/<int:user_id>/desactiver/', admin_desactiver_utilisateur, name='admin_desactiver_utilisateur'),
    path('administration/utilisateurs/<int:user_id>/supprimer/', admin_supprimer_utilisateur, name='admin_supprimer_utilisateur'),
    path('administration/historique/', admin_historique_operations, name='admin_historique_operations'),

    path('', tableau_de_bord, name='tableau_de_bord'),
    path('registre/', liste_documents, name='liste_documents'),
    path('recherche-ocr/', recherche_ocr, name='recherche_ocr'),
    path('tracabilite/', journal_audit, name='journal_audit'),

    path('api/prochain-chrono/', api_prochain_chrono, name='api_prochain_chrono_direct'),
    path('documents/nouveau/', creation_document, name='creation_document'),
    path('documents/<int:pk>/', detail_document, name='detail_document'),
    path('documents/<int:pk>/apercu/', apercu_fichier, name='apercu_fichier'),
    path('documents/<int:pk>/telecharger-original/', telechargement_original, name='telechargement_original'),
    path('documents/<int:pk>/modifier/', modification_document, name='modification_document'),
    path('documents/<int:pk>/sauvegarder-ocr/', sauvegarder_ocr, name='sauvegarder_ocr'),
    path('documents/<int:pk>/relancer-ocr/', retraiter_ocr, name='retraiter_ocr'),
    path('documents/<int:pk>/supprimer/', suppression_document, name='suppression_document'),

    path('admin/', admin.site.urls),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.BASE_DIR / 'static')
