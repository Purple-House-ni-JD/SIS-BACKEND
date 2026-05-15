from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.contrib.auth.tokens import default_token_generator
from djoser import utils


def send_activation_email(user):
    uid = utils.encode_uid(user.pk)
    token = default_token_generator.make_token(user)
    base = getattr(settings, "FRONTEND_URL", "http://localhost:5173").rstrip("/")
    link = f"{base}/activate/{uid}/{token}"
    site_name = getattr(settings, "SIS_SITE_NAME", "Student Information System")
    ctx = {
        "user": user,
        "activation_link": link,
        "site_name": site_name,
    }
    subject = f"{site_name} — verify your email"
    text = render_to_string("email/activation.txt", ctx)
    html = render_to_string("email/activation.html", ctx)
    msg = EmailMultiAlternatives(subject, text, settings.DEFAULT_FROM_EMAIL, [user.email])
    msg.attach_alternative(html, "text/html")
    msg.send(fail_silently=False)
