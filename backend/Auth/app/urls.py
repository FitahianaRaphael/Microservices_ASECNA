from django.urls import path
from .views import (
    RegisterView,
    LoginStep1View,
    LoginStep2View,
    LogoutView,
    ProfileView,
)

urlpatterns = [
    path('register/',      RegisterView.as_view(),    name='register'),
    path('login/step1/',   LoginStep1View.as_view(),  name='login-step1'),
    path('login/step2/',   LoginStep2View.as_view(),  name='login-step2'),
    path('logout/',        LogoutView.as_view(),      name='logout'),
    path('profile/',       ProfileView.as_view(),     name='profile'),
]