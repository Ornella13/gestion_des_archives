from django import forms
from django.utils import timezone

from .models import Document
from .views.documents_liste import CODES_COURTS, PREFIXES_CATEGORIES, calculer_prochain_chrono


class FormulaireDocument(forms.ModelForm):
    destinataire = forms.CharField(required=False, initial="")
    fichier = forms.FileField(required=False)

    class Meta:
        model = Document
        fields = [
            'categorie',
            'fichier',
            'titre',
            'date_doc',
            'numero',
            'emetteur',
            'destinataire',
            'texte_scan',
        ]

    def clean_numero(self):
        chrono = (self.cleaned_data.get('numero') or '').strip()
        categorie = self.cleaned_data.get('categorie', '01')
        date_doc = self.cleaned_data.get('date_doc') or timezone.now().date()
        annee = date_doc.year

        prefix = PREFIXES_CATEGORIES.get(categorie, 'FCE/DIR/DOC')
        code_court = CODES_COURTS.get(categorie, 'DOC')
        exclude_pk = self.instance.pk if self.instance and self.instance.pk else None

        ancien_cat = None
        if exclude_pk:
            ancien_cat = Document.objects.filter(pk=exclude_pk).values_list('categorie', flat=True).first()

        doublon = Document.objects.filter(numero=chrono)
        if exclude_pk:
            doublon = doublon.exclude(pk=exclude_pk)

        if not chrono or doublon.exists():
            chrono, _ = calculer_prochain_chrono(categorie, annee, exclude_pk=exclude_pk)
        elif ancien_cat and ancien_cat != categorie:
            if f"/{code_court}/" not in chrono and not chrono.startswith(f"{prefix}/"):
                chrono, _ = calculer_prochain_chrono(categorie, annee, exclude_pk=exclude_pk)

        return chrono
