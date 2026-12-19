from django.contrib import admin
from .models import Document, Historique, ProfilUtilisateur


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = (
        'numero',
        'titre',
        'categorie',
        'emetteur',
        'destinataire',
        'date_doc',
        'date_ajout'
    )
    list_filter = ('categorie', 'emetteur')
    search_fields = ('numero', 'titre', 'texte_scan', 'code_controle')
    readonly_fields = ('code_controle', 'date_ajout', 'date_modif')


@admin.register(Historique)
class HistoriqueAdmin(admin.ModelAdmin):
    list_display = ('action', 'document', 'utilisateur', 'date_heure', 'statut')
    list_filter = ('action', 'statut')
    search_fields = ('action', 'utilisateur', 'details', 'document__numero', 'document__titre')
    readonly_fields = ('date_heure',)


@admin.register(ProfilUtilisateur)
class ProfilUtilisateurAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'statut', 'service', 'date_demande', 'date_validation', 'valide_par')
    list_filter = ('statut', 'service')
    search_fields = ('utilisateur__username', 'utilisateur__email', 'utilisateur__first_name', 'service')
    readonly_fields = ('date_demande',)
