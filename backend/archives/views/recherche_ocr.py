import os
import re
from datetime import datetime
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render
from django.utils import timezone

from ..models import Document
from ..service_ocr import extraire_texte_depuis_chemin, obtenir_statut_moteur_ocr
from .ocr_texte import (
    decodage_texte_scan_inverse,
    flip_inverted_text_py,
    generate_ocr_snippet,
    normalize_text_py,
)


def _indexer_documents_vides(base_documents):
    compteur = 0
    for d in base_documents:
        if compteur >= 10:
            break
        ocr = (d.texte_scan or '').strip()
        nom_propre = re.sub(r'[_.\-]+', ' ', os.path.splitext(d.nom_fichier or '')[0]).strip()
        lignes_meta = {p.strip().lower() for p in (d.titre or '', nom_propre) if p and p.strip()}
        lignes_ocr = [l.strip().lower() for l in ocr.splitlines() if l.strip()]

        a_indexer = (
            not ocr
            or (ocr.startswith('FCE ') and '\n' not in ocr)
            or (bool(lignes_ocr) and all(l in lignes_meta for l in lignes_ocr))
        )
        if a_indexer and d.fichier and os.path.exists(d.fichier.path):
            compteur += 1
            texte, _ = extraire_texte_depuis_chemin(d.fichier.path, d.titre)
            if texte and texte.strip():
                d.texte_scan = f"{texte.strip()}\n\n{ocr}".strip() if ocr else texte.strip()
                d.save(update_fields=['texte_scan', 'date_modif'])


def _filtre_terme(terme, target):
    if target == 'ocr_only':
        return Q(texte_scan__icontains=terme)
    return (
        Q(texte_scan__icontains=terme)
        | Q(titre__icontains=terme)
        | Q(numero__icontains=terme)
        | Q(destinataire__icontains=terme)
        | Q(emetteur__icontains=terme)
        | Q(nom_fichier__icontains=terme)
    )


def _recherche_sans_accents(base_documents, mot, tokens, target):
    mot_norm = normalize_text_py(mot)
    tokens_norm = [normalize_text_py(t) for t in tokens if normalize_text_py(t)]
    ids = []

    for d in base_documents:
        texte = decodage_texte_scan_inverse(d.texte_scan or '')
        if texte != (d.texte_scan or '') and len(texte) > len(d.texte_scan or ''):
            d.texte_scan = texte
            d.save(update_fields=['texte_scan', 'date_modif'])

        blob = f"{normalize_text_py(texte)} {normalize_text_py(flip_inverted_text_py(texte))}"
        if target != 'ocr_only':
            blob += " " + " ".join([
                normalize_text_py(d.titre or ''),
                normalize_text_py(d.numero or ''),
                normalize_text_py(d.destinataire or ''),
                normalize_text_py(d.emetteur or ''),
                normalize_text_py(d.nom_fichier or ''),
            ])

        if (mot_norm and mot_norm in blob) or (tokens_norm and any(t in blob for t in tokens_norm)):
            ids.append(d.id)

    return base_documents.filter(id__in=ids) if ids else base_documents.none()


@login_required(login_url='connexion')
def recherche_ocr(request):
    query = request.GET.get('q', '').strip()
    category = request.GET.get('cat', '')
    year = request.GET.get('year', '')
    date_debut = request.GET.get('date_debut', '').strip()
    date_fin = request.GET.get('date_fin', '').strip()
    target = request.GET.get('target', 'both')

    documents = Document.objects.all()
    if category:
        documents = documents.filter(categorie=category)
    if date_debut:
        try:
            documents = documents.filter(date_doc__gte=datetime.strptime(date_debut, '%Y-%m-%d').date())
        except ValueError:
            pass
    if date_fin:
        try:
            documents = documents.filter(date_doc__lte=datetime.strptime(date_fin, '%Y-%m-%d').date())
        except ValueError:
            pass
    if year:
        if year.isdigit():
            documents = documents.filter(
                Q(numero__icontains=year) | Q(date_ajout__year=int(year)) | Q(date_doc__year=int(year))
            )
        else:
            documents = documents.filter(numero__icontains=year)

    if query:
        _indexer_documents_vides(documents)
        tokens = [t.strip() for t in re.split(r'[\s,;:.\-_/]+', query) if len(t.strip()) >= 2]
        resultats = documents.filter(_filtre_terme(query, target)).distinct()

        if not resultats.exists() and tokens:
            q_all = Q()
            for t in tokens:
                q_all &= _filtre_terme(t, target)
            resultats = documents.filter(q_all).distinct()

            if not resultats.exists():
                q_any = Q()
                for t in tokens:
                    q_any |= _filtre_terme(t, target)
                resultats = documents.filter(q_any).distinct()

        if not resultats.exists():
            resultats = _recherche_sans_accents(documents, query, tokens, target)
        documents = resultats

    results = []
    for doc in documents.order_by('-date_ajout'):
        snippet, is_ocr_match = generate_ocr_snippet(doc.texte_scan or '', query)
        results.append({'doc': doc, 'snippet': snippet, 'is_ocr_match': is_ocr_match})

    annee_courante = timezone.localdate().year
    annees_set = {annee_courante}
    for d_doc, d_ajout in Document.objects.values_list('date_doc', 'date_ajout'):
        if d_doc:
            annees_set.add(d_doc.year)
        if d_ajout:
            annees_set.add(d_ajout.year)
    if year and year.isdigit():
        annees_set.add(int(year))
    annees_disponibles = [str(a) for a in sorted(annees_set, reverse=True)]

    return render(request, 'recherche_ocr.html', {
        'results': results,
        'query': query,
        'category': category,
        'year': year,
        'annees_disponibles': annees_disponibles,
        'date_debut': date_debut,
        'date_fin': date_fin,
        'target': target,
        'total_count': len(results),
        'ocr_status': obtenir_statut_moteur_ocr(),
    })
