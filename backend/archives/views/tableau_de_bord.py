from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone
from ..models import Document


def _formater_taille(octets):
    if octets <= 0:
        return "0 Ko"
    if octets < 1024 * 1024:
        return f"{round(octets / 1024, 1)} Ko"
    if octets < 1024 * 1024 * 1024:
        return f"{round(octets / (1024 * 1024), 2)} Mo"
    return f"{round(octets / (1024 * 1024 * 1024), 2)} Go"


MOIS_COURTS = [
    (1, "Jan"), (2, "Fév"), (3, "Mar"), (4, "Avr"),
    (5, "Mai"), (6, "Juin"), (7, "Juil"), (8, "Aoû"),
    (9, "Sep"), (10, "Oct"), (11, "Nov"), (12, "Déc"),
]

MOIS_LONGS = {
    1: "Janvier", 2: "Février", 3: "Mars", 4: "Avril",
    5: "Mai", 6: "Juin", 7: "Juillet", 8: "Août",
    9: "Septembre", 10: "Octobre", 11: "Novembre", 12: "Décembre",
}


def construire_stats_histogramme(annee_param=None, vue_param=None):
    annee_courante = timezone.localdate().year
    dates = list(Document.objects.values_list('date_doc', flat=True))

    annees_presentes = sorted({d.year for d in dates if d})
    if annee_courante not in annees_presentes:
        annees_presentes.append(annee_courante)
        annees_presentes.sort()

    try:
        annee_demandee = int(annee_param) if annee_param else None
    except (TypeError, ValueError):
        annee_demandee = None

    if annee_demandee in annees_presentes:
        annee_selectionnee = annee_demandee
    else:
        annees_avec_docs = [d.year for d in dates if d]
        annee_selectionnee = max(annees_avec_docs) if annees_avec_docs else annee_courante

    comptes_mois = {m: 0 for m in range(1, 13)}
    comptes_ans = {a: 0 for a in annees_presentes}

    for d in dates:
        if not d:
            continue
        comptes_ans[d.year] = comptes_ans.get(d.year, 0) + 1
        if d.year == annee_selectionnee:
            comptes_mois[d.month] = comptes_mois.get(d.month, 0) + 1

    max_mois = max(comptes_mois.values()) if comptes_mois else 0
    barres_mois = []
    for num_mois, libelle in MOIS_COURTS:
        total = comptes_mois[num_mois]
        hauteur = max(8, round(total / max_mois * 100)) if (total > 0 and max_mois > 0) else 0
        barres_mois.append({
            'mois': num_mois,
            'libelle': libelle,
            'nom_complet': MOIS_LONGS[num_mois],
            'total': total,
            'hauteur_pct': hauteur,
        })

    total_annee = sum(comptes_mois.values())
    if total_annee > 0:
        mois_max = max(barres_mois, key=lambda x: x['total'])
        mois_pic = f"{mois_max['nom_complet']} ({mois_max['total']})"
    else:
        mois_pic = "Aucun document"

    max_an = max(comptes_ans.values()) if comptes_ans else 0
    barres_ans = []
    for a in sorted(comptes_ans.keys()):
        total = comptes_ans[a]
        hauteur = max(8, round(total / max_an * 100)) if (total > 0 and max_an > 0) else 0
        barres_ans.append({
            'annee': a,
            'total': total,
            'hauteur_pct': hauteur,
        })

    total_global = sum(comptes_ans.values())
    if total_global > 0:
        an_max = max(barres_ans, key=lambda x: x['total'])
        annee_pic = f"{an_max['annee']} ({an_max['total']})"
    else:
        annee_pic = "Aucun document"

    vue_active = 'an' if vue_param == 'an' else 'mois'

    return {
        'annee_selectionnee': annee_selectionnee,
        'annees_disponibles': sorted(annees_presentes, reverse=True),
        'barres_mois': barres_mois,
        'total_annee': total_annee,
        'mois_pic': mois_pic,
        'barres_ans': barres_ans,
        'total_global': total_global,
        'annee_pic': annee_pic,
        'vue_active': vue_active,
    }


@login_required(login_url='connexion')
def tableau_de_bord(request):
    if request.user.is_superuser:
        return redirect('admin_tableau_de_bord')

    documents = list(Document.objects.all().order_by('-date_ajout', '-id'))
    total_docs = len(documents)
    docs_avec_ocr = sum(1 for d in documents if (d.texte_scan or '').strip())
    taux_ocr = round(docs_avec_ocr / total_docs * 100) if total_docs else 0

    volume_octets = 0
    docs_avec_fichier = 0
    docs_avec_sha256 = 0
    docs_verifies = 0

    for d in documents:
        has_hash = bool(d.code_controle and len(d.code_controle.strip()) == 64)
        if has_hash:
            docs_avec_sha256 += 1

        fichier_present = bool(d.fichier and d.fichier.name and d.fichier.storage.exists(d.fichier.name))
        if fichier_present:
            docs_avec_fichier += 1
            volume_octets += int(d.fichier.size or 0)
            if has_hash:
                docs_verifies += 1
        elif has_hash:
            docs_verifies += 1

    cat_counts = {c: sum(1 for d in documents if d.categorie == c) for c in ('01', '02', '03', '04', '05')}
    dernier_controle = timezone.localtime(timezone.now()).strftime("%d/%m/%Y à %H:%M") if total_docs else "Aucun document"
    stats_histogramme = construire_stats_histogramme(
        request.GET.get('annee'),
        request.GET.get('vue_stats'),
    )

    return render(request, 'tableau_de_bord.html', {
        'total_docs': total_docs,
        'docs_avec_ocr': docs_avec_ocr,
        'taux_ocr': taux_ocr,
        'volume_octets': volume_octets,
        'volume_texte': _formater_taille(volume_octets),
        'docs_avec_fichier': docs_avec_fichier,
        'docs_avec_sha256': docs_avec_sha256,
        'docs_verifies': docs_verifies,
        'taux_sha256': round(docs_avec_sha256 / total_docs * 100) if total_docs else 0,
        'taux_fichiers': round(docs_avec_fichier / total_docs * 100) if total_docs else 0,
        'dernier_controle_integrite': dernier_controle,
        'derniers_actes': documents[:6],
        'cat_counts': cat_counts,
        'stats_histogramme': stats_histogramme,
    })
