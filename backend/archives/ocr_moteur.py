import os
import shutil


def obtenir_commande_tesseract():
    """Détecte l'exécutable Tesseract sous Windows et Linux."""
    cmd = shutil.which("tesseract")
    if cmd:
        return cmd

    windows_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe"),
        os.path.expandvars(r"%USERPROFILE%\AppData\Local\Programs\Tesseract-OCR\tesseract.exe"),
    ]
    for p in windows_paths:
        if os.path.isfile(p):
            return p
    return None


def charger_pytesseract():
    """Charge le module pytesseract et configure le chemin exécutable si détecté."""
    tesseract_path = obtenir_commande_tesseract()
    try:
        import pytesseract
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        return pytesseract, tesseract_path
    except Exception:
        return None, tesseract_path


def executer_tesseract_securise(pytesseract_module, pil_img) -> str:
    """Exécute Tesseract avec normalisation EXIF et détection de scan inversé."""
    if not pytesseract_module or pil_img is None:
        return ""

    from PIL import ImageOps
    img_prep = ImageOps.exif_transpose(pil_img)
    if img_prep.mode not in ('RGB', 'L'):
        img_prep = img_prep.convert('RGB')

    try:
        langues_dispo = pytesseract_module.get_languages(config='')
    except Exception:
        langues_dispo = []

    if langues_dispo:
        essais_lang = []
        if 'fra' in langues_dispo and 'eng' in langues_dispo:
            essais_lang.append('fra+eng')
        if 'fra' in langues_dispo:
            essais_lang.append('fra')
        if 'eng' in langues_dispo:
            essais_lang.append('eng')
        essais_lang.append(None)
    else:
        essais_lang = ['fra+eng', 'fra', 'eng', None]

    texte = ""
    for code_lang in essais_lang:
        try:
            texte = (
                pytesseract_module.image_to_string(img_prep, lang=code_lang)
                if code_lang else
                pytesseract_module.image_to_string(img_prep)
            )
            break
        except Exception:
            continue

    signatures_inverses = [
        'enoy', 'xnaissa', 'sjourssnod', 'tivavaw',
        'jafqa', 'sohpiaomot', 'uosinvuvnviy', 'aanjiuanoy'
    ]
    if texte and any(sig in texte.lower() for sig in signatures_inverses):
        rotated = img_prep.rotate(180, expand=True)
        for code_lang in essais_lang:
            try:
                rot_txt = (
                    pytesseract_module.image_to_string(rotated, lang=code_lang)
                    if code_lang else
                    pytesseract_module.image_to_string(rotated)
                )
                if rot_txt and len(rot_txt.strip()) > 10:
                    texte = rot_txt
                break
            except Exception:
                continue

    return (texte or "").strip()


def extraire_pdf(source, pytesseract_module, max_pages=10, max_img_pages=4):
    """Extrait le texte natif ou scanné d'un fichier ou flux PDF."""
    import io
    import pypdf
    from PIL import Image

    reader = pypdf.PdfReader(source)
    pages_text = []
    for p in reader.pages[:max_pages]:
        text = p.extract_text()
        if text and text.strip():
            pages_text.append(text.strip())

    if pages_text:
        return "\n\n".join(pages_text), False

    if pytesseract_module:
        img_texts = []
        for p in reader.pages[:max_img_pages]:
            for img_obj in getattr(p, 'images', []):
                try:
                    pil_img = Image.open(io.BytesIO(img_obj.data))
                    ocr_part = executer_tesseract_securise(pytesseract_module, pil_img)
                    if ocr_part:
                        img_texts.append(ocr_part)
                except Exception:
                    continue
        if img_texts:
            return "\n\n".join(img_texts), True

    return "", True
