import json
import re
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone

from ..models import Document
from .ocr_texte import decodage_texte_scan_inverse, normalize_text_py

PREFIXES_CATEGORIES = {
    '01': 'FCE/DIR/DEC',
    '02': 'FCE/DIR/NS',
    '03': 'FCE/DIR/INT',
    '04': 'FCE/DIR/EXT',
    '05': 'FCE/DIR/PV',
}
CODES_COURTS = {'01': 'DEC', '02': 'NS', '03': 'INT', '04': 'EXT', '05': 'PV'}


def calculer_prochain_chrono(cat, annee, exclude_pk=None):
    prefix = PREFIXES_CATEGORIES.get(cat, 'FCE/DIR/DOC')
    code_court = CODES_COURTS.get(cat, 'DOC')
    autres_codes = [v for k, v in CODES_COURTS.items() if k != cat]

    try:
        docs_cat = Document.objects.filter(
            Q(categorie=cat) | Q(numero__icontains=f"{prefix}/") | Q(numero__icontains=f"/{code_court}/")
        )
        if exclude_pk:
            docs_cat = docs_cat.exclude(pk=exclude_pk)

        max_seq = 0
        for doc in docs_cat:
            num = (doc.numero or '').strip()
            if not num:
                continue
            match_annee = re.search(r'/(20\d{2})/', num)
            if match_annee:
                if int(match_annee.group(1)) != annee:
                    continue
            elif doc.date_doc and doc.date_doc.year != annee:
                continue

            if f"/{code_court}/" not in num and f"{prefix}/" not in num:
                if any(f"/{autre}/" in num for autre in autres_codes):
                    continue

            match_fin = re.search(r'/(\d+)\s*$', num)
            if match_fin:
                max_seq = max(max_seq, int(match_fin.group(1)))

        seq = max_seq + 1
        chrono = f"{prefix}/{annee}/{seq:03d}"
        verif = Document.objects.exclude(pk=exclude_pk) if exclude_pk else Document.objects.all()
        while verif.filter(numero=chrono).exists():
            seq += 1
            chrono = f"{prefix}/{annee}/{seq:03d}"
        return chrono, seq
    except Exception:
        return f"{prefix}/{annee}/001", 1


def calculer_chronos_par_categorie(annee=None):
    cible = annee or timezone.now().year
    return {cat: calculer_prochain_chrono(cat, cible)[0] for cat in PREFIXES_CATEGORIES}


def _filtrer_documents(documents, query):
    mot = query.strip()
    mots = [t.strip() for t in re.split(r'[\s,;:.\-_/]+', mot) if len(t.strip()) >= 2]

    exact = documents.filter(
        Q(titre__icontains=mot)
        | Q(numero__icontains=mot)
        | Q(nom_fichier__icontains=mot)
        | Q(texte_scan__icontains=mot)
    ).distinct()
    if exact.exists():
        return exact

    if mots:
        filtre_tous = Q()
        for m in mots:
            filtre_tous &= Q(texte_scan__icontains=m) | Q(titre__icontains=m) | Q(numero__icontains=m)
        par_mots = documents.filter(filtre_tous).distinct()
        if par_mots.exists():
            return par_mots

    mot_norm = normalize_text_py(mot)
    ids = []
    for d in documents:
        texte = decodage_texte_scan_inverse(d.texte_scan or '')
        if texte != (d.texte_scan or '') and len(texte) > len(d.texte_scan or ''):
            d.texte_scan = texte
            d.save(update_fields=['texte_scan'])

        blob = f"{normalize_text_py(texte)} {normalize_text_py(d.titre)} {normalize_text_py(d.numero)}"
        if mot_norm in blob or (mots and all(normalize_text_py(m) in blob for m in mots)):
            ids.append(d.id)

    return documents.filter(id__in=ids).order_by('-date_ajout') if ids else exact


@login_required(login_url='connexion')
def liste_documents(request):
    category = request.GET.get('cat', '')
    query = request.GET.get('q', '')
    year = request.GET.get('year', '')

    documents = Document.objects.all().order_by('-date_ajout')
    if category in PREFIXES_CATEGORIES:
        documents = documents.filter(categorie=category)
    if year:
        documents = documents.filter(
            Q(numero__icontains=year) | Q(date_ajout__year=year) | Q(date_doc__year=year)
        )
    if query:
        documents = _filtrer_documents(documents, query)

    tous = Document.objects.all()
    counts = {code: tous.filter(categorie=code).count() for code in PREFIXES_CATEGORIES}
    current_year = timezone.now().year
    category_chronos = calculer_chronos_par_categorie(current_year)

    categories_info = [
        {'id': '01', 'nom': 'Décisions', 'desc': 'Décisions de la Direction, décisions administratives', 'count': counts['01'], 'icon': 'gavel'},
        {'id': '02', 'nom': 'Notes de service', 'desc': 'Notes internes, instructions de sécurité', 'count': counts['02'], 'icon': 'description'},
        {'id': '03', 'nom': 'Chrono interne', 'desc': 'Courriers et correspondances internes', 'count': counts['03'], 'icon': 'tag'},
        {'id': '04', 'nom': 'Chrono externe', 'desc': 'Courriers adressés à des organismes extérieurs', 'count': counts['04'], 'icon': 'share'},
        {'id': '05', 'nom': 'Procès-verbaux', 'desc': 'PV de réunion, PV de réception, PV de constat', 'count': counts['05'], 'icon': 'article'},
    ]

    return render(request, 'registre.html', {
        'documents': documents,
        'selected_category': category,
        'search_query': query,
        'categories_info': categories_info,
        'total_count': tous.count(),
        'current_year': current_year,
        'category_chronos': category_chronos,
        'category_chronos_json': json.dumps(category_chronos),
    })


@login_required(login_url='connexion')
def api_prochain_chrono(request):
    cat = (request.GET.get('categorie') or '01').strip()
    date_val = request.GET.get('date_doc') or ''
    exclude_raw = (request.GET.get('exclude_pk') or '').strip()
    exclude_pk = int(exclude_raw) if exclude_raw.isdigit() else None

    annee = timezone.now().year
    if date_val:
        try:
            annee = int(date_val.split('-')[0])
        except ValueError:
            pass

    chrono, seq = calculer_prochain_chrono(cat, annee, exclude_pk=exclude_pk)
    return JsonResponse({
        'chrono': chrono,
        'categorie': cat,
        'annee': annee,
        'sequence': seq,
    })
