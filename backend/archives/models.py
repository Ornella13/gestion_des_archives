from django.db import models
from django.utils import timezone
import hashlib


class Document(models.Model):
    CATEGORIES = [
        ('01', '01 — Décision (FCE/DIR/DEC)'),
        ('02', '02 — Note de service (FCE/DIR/NS)'),
        ('03', '03 — Chrono interne (FCE/DIR/INT)'),
        ('04', '04 — Chrono externe (FCE/DIR/EXT)'),
        ('05', '05 — Procès-verbal (FCE/DIR/PV)'),
    ]

    numero = models.CharField("Numéro", max_length=60, unique=True)
    titre = models.CharField("Objet", max_length=255)
    categorie = models.CharField("Catégorie", max_length=2, choices=CATEGORIES, default='01')
    date_doc = models.DateField("Date du document", default=timezone.now)
    emetteur = models.CharField("Service émetteur", max_length=120, default="Direction Générale")
    destinataire = models.CharField("Destinataire", max_length=120, blank=True, default="")
    fichier = models.FileField("Fichier scanné", upload_to='scans/%Y/%m/', null=True, blank=True)
    nom_fichier = models.CharField("Nom du fichier", max_length=255, blank=True, default="")
    texte_scan = models.TextField("Texte extrait", blank=True, default="")
    code_controle = models.CharField("Code de vérification", max_length=64, blank=True, default="")
    date_ajout = models.DateTimeField("Date d'enregistrement", auto_now_add=True)
    date_modif = models.DateTimeField("Date de modification", auto_now=True)

    class Meta:
        db_table = 'documents'
        verbose_name = "Document"
        verbose_name_plural = "Documents"
        ordering = ['-date_ajout']

    def __str__(self):
        return f"{self.numero} — {self.titre[:50]}"

    def generer_code(self, donnees=None):
        if donnees:
            self.code_controle = hashlib.sha256(donnees).hexdigest()
        elif not self.code_controle:
            texte = f"{self.numero}:{self.titre}:{self.date_doc}".encode('utf-8')
            self.code_controle = hashlib.sha256(texte).hexdigest()
        return self.code_controle

    def save(self, *args, **kwargs):
        if not self.code_controle:
            self.generer_code()
        super().save(*args, **kwargs)

    @property
    def est_pdf(self):
        nom = (self.nom_fichier or (self.fichier.name if self.fichier else "")).lower()
        return nom.endswith('.pdf')

    @property
    def type_fichier(self):
        return "PDF" if self.est_pdf else "Image"


class Historique(models.Model):
    document = models.ForeignKey(
        Document,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="historiques",
        verbose_name="Document"
    )
    action = models.CharField("Action", max_length=80)
    utilisateur = models.CharField("Utilisateur", max_length=100)
    details = models.CharField("Détails", max_length=255)
    statut = models.CharField("Statut", max_length=20, default="succes")
    date_heure = models.DateTimeField("Date et heure", default=timezone.now)

    class Meta:
        db_table = 'historique'
        verbose_name = "Historique"
        verbose_name_plural = "Historiques"
        ordering = ['-date_heure']

    def __str__(self):
        return f"{self.date_heure:%d/%m/%Y %H:%M} — {self.action} par {self.utilisateur}"


class ProfilUtilisateur(models.Model):
    STATUT_CHOIX = [
        ('en_attente', 'En attente'),
        ('approuve', 'Accepté'),
        ('rejete', 'Refusé'),
    ]

    utilisateur = models.OneToOneField(
        'auth.User',
        on_delete=models.CASCADE,
        related_name='profil',
        verbose_name="Utilisateur"
    )
    statut = models.CharField("Statut", max_length=20, choices=STATUT_CHOIX, default='en_attente')
    service = models.CharField("Service", max_length=120, blank=True, default="Secrétariat FCE")
    motif_refus = models.CharField("Motif du refus", max_length=255, blank=True, default="")
    date_demande = models.DateTimeField("Date de demande", auto_now_add=True)
    date_validation = models.DateTimeField("Date de validation", null=True, blank=True)
    valide_par = models.CharField("Validé par", max_length=100, blank=True, default="")

    class Meta:
        db_table = 'profil_utilisateur'
        verbose_name = "Profil utilisateur"
        verbose_name_plural = "Profils utilisateurs"
        ordering = ['-date_demande']

    def __str__(self):
        return f"{self.utilisateur.email or self.utilisateur.username} ({self.get_statut_display()})"
