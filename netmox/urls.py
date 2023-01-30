from django.urls import path
from . import views

urlpatterns = [
    path('connections/', views.ProxmoxConnectionListView.as_view(), name='proxmox_connection_list'),
]