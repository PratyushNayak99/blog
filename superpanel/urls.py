from django.urls import path
from .views import super_terminal_view

urlpatterns = [
    path('terminal/', super_terminal_view, name='super_terminal'),
]
