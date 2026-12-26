import html
import json
import logging
import threading
import urllib.error
import urllib.request

from django.conf import settings
from django.contrib.auth.models import User
from django.core.mail import EmailMultiAlternatives
from django.urls import reverse

logger = logging.getLogger(__name__)

BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


def _construire_url_absolue(request, nom_vue):
    base = getattr(settings, "SITE_URL", "").strip().rstrip("/")
    chemin = reverse(nom_vue)
    if base:
        return f"{base}{chemin}"
    if request is not None:
        try:
            return request.build_absolute_uri(chemin)
        except Exception:
            pass
    return chemin


def _envoyer_via_brevo(destinataires, sujet, corps_texte, corps_html):
    api_key = getattr(settings, "BREVO_API_KEY", "").strip()
    expediteur = getattr(settings, "EMAIL_EXPEDITEUR", "").strip()
    nom_expediteur = getattr(settings, "EMAIL_NOM_EXPEDITEUR", "GARE FCE — Archives").strip()

    if not api_key or not expediteur or not destinataires:
        return False

    payload = {
        "sender": {"name": nom_expediteur, "email": expediteur},
        "to": [{"email": addr} for addr in destinataires],
        "subject": sujet,
        "textContent": corps_texte,
        "htmlContent": corps_html,
    }
    req = urllib.request.Request(
        BREVO_API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return 200 <= resp.status < 300


def _envoyer_via_smtp(destinataires, sujet, corps_texte, corps_html):
    if not getattr(settings, "EMAIL_HOST", "").strip() or not destinataires:
        return False
    expediteur = getattr(settings, "DEFAULT_FROM_EMAIL", "").strip()
    msg = EmailMultiAlternatives(sujet, corps_texte, expediteur, destinataires)
    msg.attach_alternative(corps_html, "text/html")
    msg.send(fail_silently=False)
    return True


def _tache_envoi(destinataires, sujet, corps_texte, corps_html):
    try:
        if getattr(settings, "BREVO_API_KEY", "").strip():
            _envoyer_via_brevo(destinataires, sujet, corps_texte, corps_html)
        elif getattr(settings, "EMAIL_HOST", "").strip():
            _envoyer_via_smtp(destinataires, sujet, corps_texte, corps_html)
    except (urllib.error.URLError, TimeoutError, Exception) as exc:
        logger.warning("Échec d'envoi d'email (%s) : %s", sujet, exc)


def _programmer_envoi_email(destinataires, sujet, corps_texte, corps_html):
    adresses = []
    for addr in destinataires or []:
        propre = (addr or "").strip().lower()
        if propre and "@" in propre and propre not in adresses:
            adresses.append(propre)

    if not adresses:
        return

    if not getattr(settings, "BREVO_API_KEY", "").strip() and not getattr(settings, "EMAIL_HOST", "").strip():
        return

    thread = threading.Thread(
        target=_tache_envoi,
        args=(adresses, sujet, corps_texte, corps_html),
        daemon=True,
    )
    thread.start()


def _gabarit_html(titre, paragraphes, label_bouton=None, url_bouton=None):
    blocs = "".join(f'<p style="margin:0 0 12px;color:#1e293b;font-size:14px;line-height:1.55;">{p}</p>' for p in paragraphes)
    bouton = ""
    if label_bouton and url_bouton:
        bouton = (
            f'<p style="margin:20px 0 8px;">'
            f'<a href="{html.escape(url_bouton, quote=True)}" '
            f'style="display:inline-block;background:#0051d5;color:#ffffff;text-decoration:none;'
            f'font-weight:600;font-size:14px;padding:10px 20px;border-radius:6px;">'
            f'{html.escape(label_bouton)}</a></p>'
        )

    return f"""
    <div style="font-family:Arial,sans-serif;background:#f4f7fb;padding:24px;">
      <div style="max-width:560px;margin:0 auto;background:#ffffff;border:1px solid #dbe4f0;border-radius:8px;overflow:hidden;">
        <div style="background:linear-gradient(90deg,#001229,#0a2347,#0051d5);padding:18px 24px;color:#ffffff;">
          <div style="font-size:12px;letter-spacing:0.06em;opacity:0.85;">GARE FCE — ARCHIVES NUMÉRIQUES</div>
          <h2 style="margin:4px 0 0;font-size:18px;">{html.escape(titre)}</h2>
        </div>
        <div style="padding:24px;">
          {blocs}
          {bouton}
        </div>
        <div style="background:#f8fafc;border-top:1px solid #e2e8f0;padding:12px 24px;font-size:12px;color:#64748b;">
          Message automatique — Compagnie du Chemin de Fer Fianarantsoa-Côte Est (FCE).
        </div>
      </div>
    </div>
    """


def _emails_administrateurs():
    config_emails = getattr(settings, "EMAIL_ADMIN_NOTIFICATION", [])
    if config_emails:
        return list(config_emails)

    return list(
        User.objects.filter(is_superuser=True, is_active=True)
        .exclude(email__isnull=True)
        .exclude(email="")
        .values_list("email", flat=True)
    )


def notifier_admins_nouvelle_inscription(request, utilisateur, service=""):
    destinataires = _emails_administrateurs()
    if not destinataires:
        return

    nom = utilisateur.get_full_name() or utilisateur.username
    email_user = utilisateur.email or utilisateur.username
    service_propre = service or "Secrétariat FCE"
    lien = _construire_url_absolue(request, "admin_demandes_inscription")

    sujet = f"[GARE FCE] Nouvelle demande d'inscription — {nom}"
    corps_texte = (
        f"Bonjour,\n\n"
        f"Une nouvelle demande d'inscription est en attente de validation sur GARE FCE :\n"
        f"- Nom : {nom}\n"
        f"- Email : {email_user}\n"
        f"- Service : {service_propre}\n\n"
        f"Gérer les demandes : {lien}\n"
    )
    corps_html = _gabarit_html(
        "Nouvelle demande d'inscription",
        [
            "Bonjour,",
            "Un nouvel utilisateur vient de demander la création d'un compte sur la plateforme <strong>GARE FCE</strong> :",
            (
                f"<strong>Nom :</strong> {html.escape(nom)}<br>"
                f"<strong>Email :</strong> {html.escape(email_user)}<br>"
                f"<strong>Service :</strong> {html.escape(service_propre)}"
            ),
            "Merci de consulter cette demande pour l'accepter ou la refuser.",
        ],
        label_bouton="Voir les demandes d'inscription",
        url_bouton=lien,
    )
    _programmer_envoi_email(destinataires, sujet, corps_texte, corps_html)


def notifier_utilisateur_compte_accepte(request, utilisateur):
    destinataire = (utilisateur.email or "").strip()
    if not destinataire or "@" not in destinataire:
        return

    nom = utilisateur.get_full_name() or utilisateur.username
    lien = _construire_url_absolue(request, "connexion")

    sujet = "[GARE FCE] Votre compte a été accepté"
    corps_texte = (
        f"Bonjour {nom},\n\n"
        f"Votre demande d'inscription sur GARE FCE a été acceptée par l'administrateur.\n"
        f"Vous pouvez désormais vous connecter avec votre adresse email ({destinataire}) "
        f"et le mot de passe choisi lors de votre inscription.\n\n"
        f"Se connecter : {lien}\n"
    )
    corps_html = _gabarit_html(
        "Compte activé",
        [
            f"Bonjour <strong>{html.escape(nom)}</strong>,",
            "Bonne nouvelle : votre demande d'inscription sur <strong>GARE FCE</strong> a été <strong>acceptée</strong> par l'administrateur.",
            f"Vous pouvez dès maintenant vous connecter avec votre adresse email (<strong>{html.escape(destinataire)}</strong>) et le mot de passe choisi lors de votre inscription.",
        ],
        label_bouton="Se connecter à GARE FCE",
        url_bouton=lien,
    )
    _programmer_envoi_email([destinataire], sujet, corps_texte, corps_html)


def notifier_utilisateur_compte_rejete(request, utilisateur, motif=""):
    destinataire = (utilisateur.email or "").strip()
    if not destinataire or "@" not in destinataire:
        return

    nom = utilisateur.get_full_name() or utilisateur.username
    motif_propre = (motif or "").strip()
    sujet = "[GARE FCE] Suite de votre demande d'inscription"
    ligne_motif_txt = f"\nMotif indiqué : {motif_propre}\n" if motif_propre else "\n"
    corps_texte = (
        f"Bonjour {nom},\n\n"
        f"Votre demande d'inscription sur GARE FCE n'a pas été acceptée par l'administrateur."
        f"{ligne_motif_txt}\n"
        f"Pour plus d'informations, veuillez contacter l'administration FCE.\n"
    )
    paragraphes = [
        f"Bonjour <strong>{html.escape(nom)}</strong>,",
        "Votre demande d'inscription sur <strong>GARE FCE</strong> n'a pas été acceptée par l'administrateur.",
    ]
    if motif_propre:
        paragraphes.append(f"<strong>Motif indiqué :</strong> {html.escape(motif_propre)}")
    paragraphes.append("Pour plus d'informations, veuillez vous rapprocher de l'administration FCE.")

    corps_html = _gabarit_html("Demande non retenue", paragraphes)
    _programmer_envoi_email([destinataire], sujet, corps_texte, corps_html)