from django.shortcuts import render

# Create your views here.
from django.utils import timezone
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens  import RefreshToken
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken

from .models       import CustomUser
from .serializers  import (
    RegisterSerializer,
    LoginStep1Serializer,
    LoginStep2Serializer,
    UserProfileSerializer,
)
from .utils import generate_otp, send_otp_email, otp_is_valid


# ──────────────────────────────────────────
# REGISTER
# ──────────────────────────────────────────
class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Compte créé avec succès."},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ──────────────────────────────────────────
# LOGIN — Étape 1 : vérif identifiants + envoi OTP
# ──────────────────────────────────────────
class LoginStep1View(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginStep1Serializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email    = serializer.validated_data['email']
        password = serializer.validated_data['password']

        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            return Response(
                {"error": "Identifiants invalides."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.check_password_sha256(password):
            return Response(
                {"error": "Identifiants invalides."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.is_active:
            return Response(
                {"error": "Compte désactivé."},
                status=status.HTTP_403_FORBIDDEN
            )

        # Génération & envoi OTP
        otp = generate_otp()
        user.otp_secret  = otp
        user.otp_created = timezone.now()
        user.save(update_fields=['otp_secret', 'otp_created'])

        try:
            send_otp_email(user, otp)
        except Exception as e:
            return Response(
                {"error": f"Impossible d'envoyer l'OTP : {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response(
            {"message": "OTP envoyé à votre adresse e-mail."},
            status=status.HTTP_200_OK
        )


# ──────────────────────────────────────────
# LOGIN — Étape 2 : vérif OTP → JWT
# ──────────────────────────────────────────
class LoginStep2View(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginStep2Serializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        email     = serializer.validated_data['email']
        otp_input = serializer.validated_data['otp']

        try:
            user = CustomUser.objects.get(email=email)
        except CustomUser.DoesNotExist:
            return Response({"error": "Utilisateur introuvable."}, status=400)

        if not otp_is_valid(user, otp_input):
            return Response(
                {"error": "OTP invalide ou expiré."},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # Invalidation de l'OTP après utilisation
        user.otp_secret  = None
        user.otp_created = None
        user.save(update_fields=['otp_secret', 'otp_created'])

        # Génération des tokens JWT
        refresh = RefreshToken.for_user(user)
        return Response({
            "access":  str(refresh.access_token),
            "refresh": str(refresh),
            "user":    UserProfileSerializer(user).data,
        }, status=status.HTTP_200_OK)


# ──────────────────────────────────────────
# LOGOUT : blacklist du refresh token
# ──────────────────────────────────────────
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response(
                {"error": "Le refresh token est requis."},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(
                {"message": "Déconnexion réussie. Token invalidé."},
                status=status.HTTP_205_RESET_CONTENT
            )
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


# ──────────────────────────────────────────
# PROFIL (route protégée — test)
# ──────────────────────────────────────────
class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserProfileSerializer(request.user).data)