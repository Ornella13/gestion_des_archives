import json
from django.utils import timezone
from .views.documents_liste import calculer_chronos_par_categorie


def chronos_context(request):
    annee = timezone.now().year
    chronos = calculer_chronos_par_categorie(annee)
    return {
        'current_year': annee,
        'category_chronos': chronos,
        'category_chronos_json': json.dumps(chronos),
    }


contexte_chronos = chronos_context
