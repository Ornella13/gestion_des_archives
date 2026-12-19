from .admin_actions import (
    admin_accepter_utilisateur,
    admin_activer_utilisateur,
    admin_desactiver_utilisateur,
    admin_rejeter_utilisateur,
    admin_supprimer_utilisateur,
)
from .admin_historique import admin_historique_operations
from .admin_vues import (
    admin_demandes_inscription,
    admin_gestion_utilisateurs,
    admin_tableau_de_bord,
)
from .assets import icone_favori, logo_fce
from .auth import connexion_vue, deconnexion_vue, inscription_vue
from .documents_crud import (
    creation_document,
    modification_document,
    suppression_document,
)
from .documents_detail import (
    apercu_fichier,
    detail_document,
    retraiter_ocr,
    sauvegarder_ocr,
    telechargement_original,
)
from .documents_liste import api_prochain_chrono, liste_documents
from .journal import journal_audit
from .ocr_texte import decodage_texte_scan_inverse
from .recherche_ocr import recherche_ocr
from .tableau_de_bord import tableau_de_bord

__all__ = [
    'admin_accepter_utilisateur',
    'admin_activer_utilisateur',
    'admin_demandes_inscription',
    'admin_desactiver_utilisateur',
    'admin_gestion_utilisateurs',
    'admin_historique_operations',
    'admin_rejeter_utilisateur',
    'admin_supprimer_utilisateur',
    'admin_tableau_de_bord',
    'apercu_fichier',
    'api_prochain_chrono',
    'connexion_vue',
    'creation_document',
    'decodage_texte_scan_inverse',
    'deconnexion_vue',
    'detail_document',
    'icone_favori',
    'inscription_vue',
    'journal_audit',
    'liste_documents',
    'logo_fce',
    'modification_document',
    'recherche_ocr',
    'retraiter_ocr',
    'sauvegarder_ocr',
    'suppression_document',
    'tableau_de_bord',
    'telechargement_original',
]
