import hashlib
from rest_framework import serializers
from .models import CustomUser


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model  = CustomUser
        fields = [
            'username', 'first_name', 'last_name',
            'email', 'tel', 'role', 'departement', 'password',
        ]

    def create(self, validated_data):
        raw_pw = validated_data.pop('password')
        user   = CustomUser(**validated_data)
        user.password = hashlib.sha256(raw_pw.encode()).hexdigest()
        user.save()
        return user


class LoginStep1Serializer(serializers.Serializer):
    """Étape 1 : identifiants → envoi OTP"""
    email    = serializers.EmailField()
    password = serializers.CharField()


class LoginStep2Serializer(serializers.Serializer):
    """Étape 2 : vérification OTP → tokens JWT"""
    email = serializers.EmailField()
    otp   = serializers.CharField(max_length=6)


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model  = CustomUser
        fields = [
            'id', 'username', 'first_name', 'last_name',
            'email', 'tel', 'role', 'departement', 'date_joined',
        ]