from django.urls import path
from . import views

urlpatterns = [
    path('connections/', views.ProxmoxConnectionListView.as_view(), name='proxmox_connection_list'),
    path('connections/add/', views.ProxmoxConnectionEditView.as_view(), name='proxmox_connection_add'),
    path('connections/add/<int:pk>/edit', views.ProxmoxConnectionEditView.as_view(), name='proxmox_connection_edit'),
]