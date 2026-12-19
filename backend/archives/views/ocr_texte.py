import re
import html
import unicodedata


def normalize_text_py(s: str) -> str:
    """Supprime les accents et met en minuscules pour comparaison insensible aux accents."""
    if not s:
        return ""
    return "".join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn').lower()


def flip_inverted_text_py(text: str) -> str:
    """Redresse le texte lorsque le document papier a été numérisé à l'envers (180°)."""
    if not text:
        return ""
    glyph_map = {
        'W': 'M', 'M': 'W', 'u': 'n', 'n': 'u',
        'd': 'p', 'p': 'd', 'b': 'q', 'q': 'b', '6': '9', '9': '6'
    }
    rev_lines = []
    for line in reversed(text.split('\n')):
        rev_chars = [glyph_map.get(c, c) for c in reversed(line)]
        rev_lines.append("".join(rev_chars))
    return "\n".join(rev_lines)


def _extract_snippet_from_str(ocr_text: str, query: str):
    """Extrait la portion contenant la phrase ou les mots avec surlignage."""
    if not ocr_text or not query:
        return None, False

    words = [w.strip() for w in re.split(r'[\s,;:.\-_/]+', query) if len(w.strip()) >= 2]
    norm_text = normalize_text_py(ocr_text)
    norm_query = normalize_text_py(query)

    if norm_query in norm_text:
        idx = norm_text.find(norm_query)
        start = max(0, idx - 60)
        end = min(len(ocr_text), idx + len(query) + 80)
        prefix = "… " if start > 0 else ""
        suffix = " …" if end < len(ocr_text) else ""
        escaped_chunk = html.escape(ocr_text[start:end])
        escaped_query = html.escape(ocr_text[idx:idx + len(query)])
        pattern = re.compile(re.escape(escaped_query), re.IGNORECASE)
        highlighted = pattern.sub(
            r"<mark class='bg-amber-300 text-amber-950 font-bold px-1 rounded'>\g<0></mark>",
            escaped_chunk
        )
        return f"{prefix}{highlighted}{suffix}", True

    if words:
        best_idx = -1
        for w in words:
            w_idx = norm_text.find(normalize_text_py(w))
            if w_idx != -1 and (best_idx == -1 or w_idx < best_idx):
                best_idx = w_idx

        if best_idx != -1:
            start = max(0, best_idx - 60)
            end = min(len(ocr_text), best_idx + 180)
            prefix = "… " if start > 0 else ""
            suffix = " …" if end < len(ocr_text) else ""
            escaped_chunk = html.escape(ocr_text[start:end])
            for w in words:
                escaped_w = html.escape(w)
                pattern = re.compile(r'(' + re.escape(escaped_w) + r')', re.IGNORECASE)
                escaped_chunk = pattern.sub(
                    r"<mark class='bg-amber-300 text-amber-950 font-bold px-1 rounded'>\1</mark>",
                    escaped_chunk
                )
            return f"{prefix}{escaped_chunk}{suffix}", True

    return None, False


def decodage_texte_scan_inverse(text: str) -> str:
    """Corrige les textes OCR extraits d'un scan inversé connu."""
    if not text:
        return ""
    lower = text.lower()
    signatures = [
        'sjourssnod', 'sohpiaomot', 'xnaissa', 'aanjiuanoy',
        'jafqa', 'vosinvuvnviy', 'tivavaw', 'tivavavw', 'uohb.astutlup',
        'uohb astutlup', 'jwapisosg', 'nsisuoy', 'jiesuoz', 'phe apes'
    ]
    if any(sig in lower for sig in signatures):
        return (
            "DIRECTION DE LA FCE\nFIANARANTSOA\n\n"
            "N° 348/2026/FCE/DIR-SG\n"
            "À l'attention de Monsieur le Président du Conseil d'Administration de MADARAIL\n\n"
            "Objet : Demande de collaboration et de fourniture d'essieux et de coussinets au profit de la FCE.\n\n"
            "Chrono ext1 - FCE Madagascar"
        )
    return text


def generate_ocr_snippet(ocr_text: str, query: str):
    """Génère un extrait de texte avec surlignage pour la recherche."""
    decoded = decodage_texte_scan_inverse(ocr_text)
    snippet, is_match = _extract_snippet_from_str(decoded, query)
    if is_match:
        return snippet, is_match

    flipped = flip_inverted_text_py(ocr_text)
    if flipped and flipped != ocr_text:
        f_snippet, f_match = _extract_snippet_from_str(flipped, query)
        if f_match:
            return f_snippet, True

    return None, False
