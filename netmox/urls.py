from django.urls import path
from netbox.views.generic import ObjectChangeLogView

from netmox import views, models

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
    path('connections/<int:pk>/comparison/', views.ProxmoxClusterComparisonView.as_view(),
         name='proxmoxconnection_comparison'),
    path('connections/<int:pk>/comparison/', views.ProxmoxClusterComparisonView.as_view(),
         name='proxmoxconnection_comparison'),
    path('connections/<int:pk>/comparison/', views.ProxmoxClusterComparisonView.as_view(),
         name='proxmoxconnection_comparison'),

    path('node-comparison/display/<int:connection_pk>/<str:node_name>',
         views.node_comparison_display,
         name='node_comparison_display'),
    path('node_comparison/update-netbox/<int:connection_pk>/<str:node_name>/<str:key>/<str:value>/',
         views.node_comparison_update_netbox,
         name='node_comparison_update_netbox'),
    path('node_comparison/update-proxmox/<int:connection_pk>/<str:node_name>/<str:key>/<str:value>/',
         views.node_comparison_update_proxmox,
         name='node_comparison_update_proxmox'),

    path('virtual-machine-references/add/', views.ProxmoxVirtualMachineReferenceEditView.as_view(),
         name='proxmoxvirtualmachinereference_add'),
    path('virtual-machine-references/<int:pk>/edit/', views.ProxmoxVirtualMachineReferenceEditView.as_view(),
         name='proxmoxvirtualmachinereference_edit'),
    path('virtual-machine-references/<int:pk>/delete/', views.ProxmoxVirtualMachineReferenceDeleteView.as_view(),
         name='proxmoxvirtualmachinereference_delete'),
]
