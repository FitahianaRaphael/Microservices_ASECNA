from django.db import models
import hashlib
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone


class CustomUserManager(BaseUserManager):

    def create_user(self, email, username, password=None, **extra):
        if not email:
            raise ValueError("L'email est obligatoire")
        email = self.normalize_email(email)
        user  = self.model(email=email, username=username, **extra)
        if password:
            # Stockage SHA-256 manuel
            user.password = hashlib.sha256(password.encode()).hexdigest()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra):
        extra.setdefault('is_staff',     True)
        extra.setdefault('is_superuser', True)
        extra.setdefault('role',         'Admin')
        return self.create_user(email, username, password, **extra)


class CustomUser(AbstractBaseUser, PermissionsMixin):

    ROLE_CHOICES = [
        ('Admin',       'Admin'),
        ('Technicien',  'Technicien'),
        ('Agent',       'Agent'),
        ('Directeur',   'Directeur'),
    ]
    DEPT_CHOICES = [
        ('RSI',      'RSI'),
        ('HIS',      'HIS'),
        ('ADEMA',    'ADEMA'),
        ('AIRLINES', 'AIRLINES'),
    ]

    username     = models.CharField(max_length=50)
    last_name    = models.CharField(max_length=50)
    first_name   = models.CharField(max_length=50)
    email        = models.EmailField(unique=True)
    tel          = models.CharField(max_length=20)
    role         = models.CharField(max_length=20, choices=ROLE_CHOICES)
    departement  = models.CharField(max_length=20, choices=DEPT_CHOICES)

    is_active    = models.BooleanField(default=True)
    is_staff     = models.BooleanField(default=False)
    date_joined  = models.DateTimeField(default=timezone.now)

    # OTP
    otp_secret   = models.CharField(max_length=64,  blank=True, null=True)
    otp_created  = models.DateTimeField(blank=True,  null=True)

    objects      = CustomUserManager()

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"

    # Vérifie le mot de passe SHA-256
    def check_password_sha256(self, raw_password: str) -> bool:
        return self.password == hashlib.sha256(raw_password.encode()).hexdigest()