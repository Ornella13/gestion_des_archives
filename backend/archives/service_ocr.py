import os
import re
import hashlib
from .ocr_moteur import (
    obtenir_commande_tesseract,
    charger_pytesseract,
    executer_tesseract_securise,
    extraire_pdf,
)

EXTENSIONS_IMAGE = ('.png', '.jpg', '.jpeg', '.tif', '.tiff', '.bmp', '.webp')


def calculer_sha256_fichier(uploaded_file) -> str:
    """Calcule l'empreinte SHA-256 du fichier scanné d'origine."""
    sha = hashlib.sha256()
    for chunk in uploaded_file.chunks():
        sha.update(chunk)
    uploaded_file.seek(0)
    return sha.hexdigest()


def verifier_integrite_fichier(chemin_fichier, code_enregistre):
    if not chemin_fichier or not os.path.exists(chemin_fichier):
        return 'absent'
    if not code_enregistre:
        return 'non_calcule'

    sha = hashlib.sha256()
    with open(chemin_fichier, 'rb') as fichier:
        while True:
            bloc = fichier.read(8192)
            if not bloc:
                break
            sha.update(bloc)

    if sha.hexdigest() == code_enregistre:
        return 'valide'
    return 'modifie'


def extraire_texte_ocr_arriere_plan(uploaded_file, file_name: str, document_title: str = "", user_manual_text: str = "") -> str:
    """Extrait le texte du document scanné lors de l'enregistrement."""
    extracted_text = ""
    lower_name = (file_name or "").lower()
    pytesseract_module, _ = charger_pytesseract()

    try:
        uploaded_file.seek(0)
    except Exception:
        pass

    if lower_name.endswith('.pdf'):
        try:
            extracted_text, _ = extraire_pdf(uploaded_file, pytesseract_module, max_pages=10, max_img_pages=4)
        except Exception:
            pass
    elif lower_name.endswith(EXTENSIONS_IMAGE) and pytesseract_module:
        try:
            from PIL import Image
            img = Image.open(uploaded_file)
            extracted_text = executer_tesseract_securise(pytesseract_module, img)
        except Exception:
            pass

    try:
        uploaded_file.seek(0)
    except Exception:
        pass

    cleaned_name = re.sub(r'[_.\-]+', ' ', os.path.splitext(file_name)[0]) if file_name else ""
    tokens = [
        part.strip()
        for part in (user_manual_text, extracted_text, document_title, cleaned_name)
        if part and part.strip()
    ]
    return "\n\n".join(tokens).strip()


def obtenir_statut_moteur_ocr():
    """Vérifie la disponibilité des modules OCR (pypdf, pytesseract, Tesseract)."""
    status = {
        'has_pypdf': False,
        'has_pytesseract': False,
        'tesseract_cmd': None,
        'is_fully_ready': False,
        'mode': 'Manuel',
        'message': ''
    }
    try:
        import pypdf  # noqa: F401
        status['has_pypdf'] = True
    except Exception:
        status['has_pypdf'] = False

    pytesseract_module, tesseract_path = charger_pytesseract()
    status['tesseract_cmd'] = tesseract_path
    status['has_pytesseract'] = pytesseract_module is not None

    if status['has_pytesseract'] and status['tesseract_cmd']:
        status['is_fully_ready'] = True
        status['mode'] = 'Automatique (Tesseract)'
        status['message'] = "Moteur OCR Tesseract actif. Les scans (PDF et photos) sont lus automatiquement."
    elif status['has_pypdf']:
        status['mode'] = 'PDF Texte uniquement'
        status['message'] = "Lecture des PDF textuels active. Pour les scans photos (JPG/PNG), installez Tesseract."
    else:
        status['mode'] = 'Saisie assistée'
        status['message'] = "Bibliothèques OCR non détectées dans l'environnement Python."

    return status


def extraire_texte_depuis_chemin(file_path: str, document_title: str = "") -> tuple[str, str]:
    """Exécute l'extraction OCR directement depuis le fichier présent sur disque."""
    if not file_path or not os.path.exists(file_path):
        return "", "Fichier introuvable sur le disque."

    lower_name = os.path.basename(file_path).lower()
    pytesseract_module, _ = charger_pytesseract()

    if lower_name.endswith('.pdf'):
        try:
            text, est_scan = extraire_pdf(file_path, pytesseract_module, max_pages=15, max_img_pages=5)
            if text and not est_scan:
                return text, f"Succès : {len(text.split())} mots extraits du document PDF."
            if text and est_scan:
                return text, f"Succès OCR : {len(text.split())} mots reconnus dans les pages scannées."
            if pytesseract_module:
                return "", "Le PDF est un scan d'images, mais aucun texte lisible n'a pu être extrait."
            return "", "Ce PDF est une image scannée sans texte numérique. Installez Tesseract pour l'OCR automatique."
        except Exception as e:
            return "", f"Erreur de lecture PDF : {str(e)}"

    elif lower_name.endswith(EXTENSIONS_IMAGE):
        if pytesseract_module:
            try:
                from PIL import Image
                img = Image.open(file_path)
                extracted_text = executer_tesseract_securise(pytesseract_module, img)
                if extracted_text:
                    return extracted_text, f"Succès OCR : {len(extracted_text.split())} mots reconnus sur l'image scannée."
                return "", "L'OCR a analysé l'image mais n'a pas détecté de caractères distincts."
            except Exception as e:
                return "", f"Erreur OCR image : {str(e)}"
        return "", "Tesseract OCR n'est pas encore installé sur Windows pour reconnaître le texte de cette image."

    return "", "Format de fichier non pris en charge pour l'OCR."
