import random
import string
from django.core.mail import send_mail
from django.utils import timezone
from django.conf import settings
import threading

def generate_otp(length: int = 6) -> str:
    return ''.join(random.choices(string.digits, k=length))


# def send_otp_email(user, otp: str):
#     subject = "Votre code OTP de connexion"
#     message = (
#         f"Bonjour {user.first_name},\n\n"
#         f"Votre code OTP est : {otp}\n"
#         f"Il est valide pendant {settings.OTP_EXPIRY_SECONDS // 60} minutes.\n\n"
#         "Si vous n'êtes pas à l'origine de cette demande, ignorez ce message."
#     )
#     send_mail(
#         subject,
#         message,
#         settings.DEFAULT_FROM_EMAIL,   # ← expéditeur vérifié SendGrid
#         [user.email],
#         fail_silently=False,
#     )


def send_otp_email(user, otp: str):
    subject = "Votre code OTP de connexion"
    message = (
        f"Bonjour {user.first_name},\n\n"
        f"Votre code OTP est : {otp}\n"
        f"Il est valide pendant {settings.OTP_EXPIRY_SECONDS // 60} minutes.\n\n"
        "Si vous n'êtes pas à l'origine de cette demande, ignorez ce message."
    )

    # Envoi dans un thread séparé → ne bloque plus la requête
    thread = threading.Thread(
        target=send_mail,
        args=(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email]),
        kwargs={'fail_silently': False}
    )
    thread.start()

def otp_is_valid(user, otp_input: str) -> bool:
    if not user.otp_secret or not user.otp_created:
        return False
    elapsed = (timezone.now() - user.otp_created).total_seconds()
    if elapsed > settings.OTP_EXPIRY_SECONDS:
        return False
    return user.otp_secret == otp_input