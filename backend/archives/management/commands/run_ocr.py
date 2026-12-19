import os
from django.core.management.base import BaseCommand
from archives.models import Document
from archives.service_ocr import extraire_texte_depuis_chemin, obtenir_statut_moteur_ocr

class Command(BaseCommand):
    help = "Extrait et met à jour automatiquement le texte OCR pour tous les documents scannés enregistrés."

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force la ré-extraction OCR même si le document a déjà un texte OCR enregistré.',
        )

    def handle(self, *args, **options):
        force = options.get('force', False)
        status = obtenir_statut_moteur_ocr()
        self.stdout.write(self.style.NOTICE(f"Statut OCR : {status['mode']} — {status['message']}"))

        docs = Document.objects.all()
        total = docs.count()
        processed = 0
        updated = 0

        for doc in docs:
            processed += 1
            if not doc.fichier:
                continue

            if doc.texte_scan and not force:
                self.stdout.write(f"[{processed}/{total}] {doc.numero} : Texte OCR déjà présent (ignorer).")
                continue

            try:
                file_path = doc.fichier.path
            except Exception:
                file_path = None

            if not file_path or not os.path.exists(file_path):
                self.stdout.write(self.style.WARNING(f"[{processed}/{total}] {doc.numero} : Fichier physique introuvable."))
                continue

            self.stdout.write(f"[{processed}/{total}] Analyse OCR de {doc.numero} ({doc.nom_fichier})...")
            text, msg = extraire_texte_depuis_chemin(file_path, doc.titre)
            
            if text:
                doc.texte_scan = text
                doc.save(update_fields=['texte_scan', 'date_modif'])
                updated += 1
                self.stdout.write(self.style.SUCCESS(f"  -> {msg}"))
            else:
                self.stdout.write(self.style.WARNING(f"  -> {msg}"))

        self.stdout.write(self.style.SUCCESS(f"\nTerminé ! {updated} document(s) mis à jour avec le texte OCR."))
