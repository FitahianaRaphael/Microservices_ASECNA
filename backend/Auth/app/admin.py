from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display  = ('email', 'first_name', 'last_name', 'role', 'departement', 'is_active')
    list_filter   = ('role', 'departement', 'is_active')
    search_fields = ('email', 'first_name', 'last_name')
    ordering      = ('email',)
    fieldsets = (
        (None,           {'fields': ('email', 'password')}),
        ('Informations', {'fields': ('username', 'first_name', 'last_name', 'tel', 'role', 'departement')}),
        ('Permissions',  {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Dates',        {'fields': ('date_joined', 'last_login')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields':  ('email', 'username', 'first_name', 'last_name',
                        'tel', 'role', 'departement', 'password1', 'password2'),
        }),
    )