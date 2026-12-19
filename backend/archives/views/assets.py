from django.conf import settings
from django.http import FileResponse, HttpResponse


def icone_favori(request):
    """Fournit l'icône de favori (favicon) FCE."""
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="32" height="32">
      <rect width="32" height="32" rx="6" fill="#001229"/>
      <circle cx="16" cy="16" r="13" fill="#0f2744" stroke="#316bf3" stroke-width="1.5"/>
      <path d="M10 8h12c1.1 0 2 .9 2 2v9c0 1.66-1.34 3-3 3l1.5 2v1h-3l-1.5-2h-4L12.5 25h-3v-1L11 22c-1.66 0-3-1.34-3-3v-9c0-1.1.9-2 2-2zm0 3v4h12v-4H10zm2 7a1.5 1.5 0 100-3 1.5 1.5 0 000 3zm8 0a1.5 1.5 0 100-3 1.5 1.5 0 000 3z" fill="#ffffff"/>
    </svg>"""
    return HttpResponse(svg, content_type="image/svg+xml")


def logo_fce(request):
    """Sert le logo officiel FCE depuis les fichiers statiques ou le SVG intégré."""
    base_dir = settings.BASE_DIR
    candidates = [
        base_dir / 'static' / 'fce-logo.jpg',
        base_dir / 'static' / 'fce-logo.jpeg',
        base_dir / 'static' / 'logo.jpg',
        base_dir / 'static' / 'image.jpg',
        base_dir.parent / 'static' / 'fce-logo.jpg',
        base_dir.parent / 'static' / 'fce-logo.jpeg',
        base_dir.parent / 'fce-logo.jpg',
        base_dir.parent / 'fce-logo.jpeg',
        base_dir / 'static' / 'fce-logo.png',
        base_dir.parent / 'static' / 'fce-logo.png',
        base_dir.parent / 'fce-logo.png',
        base_dir / 'static' / 'fce-logo.svg',
    ]

    for cand in candidates:
        if cand.is_file() and cand.stat().st_size > 0:
            suffix = cand.suffix.lower()
            if suffix == '.svg':
                mime = 'image/svg+xml'
            elif suffix == '.png':
                mime = 'image/png'
            else:
                mime = 'image/jpeg'
            return FileResponse(open(cand, "rb"), content_type=mime)

    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 310" width="420" height="310">
      <rect width="420" height="310" fill="#ffffff" rx="8" />
      <g fill="none" stroke="#009cd9" stroke-linecap="round" stroke-linejoin="round">
        <path d="M 125 90 C 135 32, 280 20, 360 88" stroke-width="7" />
        <path d="M 105 200 C 135 240, 275 250, 345 195" stroke-width="7" />
        <path d="M 28 92 C 16 92, 16 112, 28 112 L 80 112 L 80 142 C 80 156, 102 156, 102 142 L 102 112 L 126 112 C 145 112, 145 92, 126 92 L 102 92 L 102 75 C 102 60, 80 60, 80 75 L 80 92 Z" fill="#ffffff" stroke-width="5" />
        <path d="M 80 142 L 80 178 C 80 196, 102 196, 102 178 L 102 142" stroke-width="5" fill="#ffffff" />
        <path d="M 205 106 C 185 90, 150 96, 136 122 C 120 152, 130 188, 162 196 C 188 202, 206 186, 210 174 C 215 160, 198 152, 194 164 C 190 174, 178 182, 164 178 C 144 172, 138 148, 148 128 C 158 110, 180 106, 194 116 C 206 126, 216 116, 205 106 Z" fill="#ffffff" stroke-width="4.5" />
        <path d="M 282 92 L 232 92 C 220 92, 220 110, 232 110 L 260 110 L 260 134 L 274 134 C 285 134, 285 148, 274 148 L 260 148 L 260 174 L 284 174 C 298 174, 308 186, 322 198 C 330 206, 320 220, 308 214 C 296 206, 286 194, 270 194 L 232 194 C 218 194, 218 92, 232 92" stroke-width="5" fill="#ffffff" />
        <path d="M 308 214 L 332 194 C 344 184, 356 196, 345 208 L 322 228 C 304 242, 284 228, 296 216" stroke-width="4.5" fill="#ffffff" />
      </g>
      <text x="24" y="172" font-family="'Segoe UI', 'Trebuchet MS', sans-serif" font-style="italic" font-size="21" fill="#4fafe0" font-weight="600">Depuis 1936</text>
      <g font-family="'Segoe UI', 'Trebuchet MS', sans-serif" font-style="italic" font-weight="700" fill="#0080be">
        <text x="24" y="248" font-size="22">Efa Ela Nitaterana • • •</text>
        <text x="64" y="286" font-size="22">• • • Sady Mbola Hianteherana</text>
      </g>
    </svg>"""
    return HttpResponse(svg, content_type="image/svg+xml")
