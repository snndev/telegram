from django.urls import path
from .views import *

urlpatterns = [
    path('', home, name='home'),
    path('login/', user_login, name='login'),
    path('login-by-qr/', loginq, name='login-by-qr'),
    path('verify/', verify, name='verify'),
]