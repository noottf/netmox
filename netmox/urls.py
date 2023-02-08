from django.urls import path
from netbox.views.generic import ObjectChangeLogView
from . import views, models

urlpatterns = [
    path('connections/', views.ProxmoxConnectionListView.as_view(),
         name='proxmoxconnection_list'),
    path('connections/add/', views.ProxmoxConnectionEditView.as_view(),
         name='proxmoxconnection_add'),
    path('connections/<int:pk>/', views.ProxmoxConnectionView.as_view(),
         name='proxmoxconnection'),
    path('connections/<int:pk>/edit/', views.ProxmoxConnectionEditView.as_view(),
         name='proxmoxconnection_edit'),
    path('connections/<int:pk>/delete/', views.ProxmoxConnectionDeleteView.as_view(),
         name='proxmoxconnection_delete'),
    path('connections/<int:pk>/changelog/', ObjectChangeLogView.as_view(),
         name='proxmoxconnection_changelog',
         kwargs={
             'model': models.ProxmoxConnection
         }),

    path('connections/<int:pk>/comparison/', views.ProxmoxClusterComparison.as_view(),
         name='proxmoxconnection_comparison'),

    path('comparisons/', views.ComparisonView.as_view(), name='comparison')
]
