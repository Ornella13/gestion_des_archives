from datetime import datetime, time
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render
from django.utils import timezone
from ..models import Historique


@login_required(login_url='connexion')
def journal_audit(request):
    filtre_action = (request.GET.get('action') or 'TOUS').strip()
    date_debut = (request.GET.get('date_debut') or '').strip()
    date_fin = (request.GET.get('date_fin') or '').strip()

    qs = Historique.objects.select_related('document').order_by('-date_heure')
    if not request.user.is_superuser:
        noms = [v.strip() for v in (request.user.get_full_name(), request.user.username, request.user.email) if v and v.strip()]
        if noms:
            filtre = Q()
            for nom in noms:
                filtre |= Q(utilisateur__iexact=nom)
            qs = qs.filter(filtre)
        else:
            qs = qs.none()

    if filtre_action and filtre_action != 'TOUS':
        qs = qs.filter(action__icontains=filtre_action)

    tz = timezone.get_current_timezone()
    if date_debut:
        try:
            d_deb = datetime.strptime(date_debut, '%Y-%m-%d').date()
            qs = qs.filter(date_heure__gte=timezone.make_aware(datetime.combine(d_deb, time.min), tz))
        except ValueError:
            date_debut = ''

    if date_fin:
        try:
            d_fin = datetime.strptime(date_fin, '%Y-%m-%d').date()
            qs = qs.filter(date_heure__lte=timezone.make_aware(datetime.combine(d_fin, time.max), tz))
        except ValueError:
            date_fin = ''

    return render(request, 'journal_audit.html', {
        'operations': list(qs[:150]),
        'filtre_action': filtre_action,
        'date_debut': date_debut,
        'date_fin': date_fin,
        'total_operations': qs.count(),
    })
