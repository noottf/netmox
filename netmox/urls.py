from django.urls import path
from netbox.views.generic import ObjectChangeLogView

from netmox import views, models

urlpatterns = [
    path('connection/', views.ProxmoxConnectionListView.as_view(),
         name='proxmoxconnection_list'),
    path('connection/add/', views.ProxmoxConnectionEditView.as_view(),
         name='proxmoxconnection_add'),
    path('connection/<int:pk>/', views.ProxmoxConnectionView.as_view(),
         name='proxmoxconnection'),
    path('connection/<int:pk>/edit/', views.ProxmoxConnectionEditView.as_view(),
         name='proxmoxconnection_edit'),
    path('connection/<int:pk>/delete/', views.ProxmoxConnectionDeleteView.as_view(),
         name='proxmoxconnection_delete'),
    path('connection/<int:pk>/changelog/', ObjectChangeLogView.as_view(),
         name='proxmoxconnection_changelog',
         kwargs={
             'model': models.ProxmoxConnection
         }),
    path('connection/<int:pk>/comparison/', views.ProxmoxClusterComparisonView.as_view(),
         name='proxmoxconnection_comparison'),

    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/',
         views.node_comparison_display,
         name='node_comparison_display'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/create-netbox/',
         views.node_comparison_create_netbox,
         name='node_comparison_create_netbox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/create-proxmox/',
         views.node_comparison_create_proxmox,
         name='node_comparison_create_proxmox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/update-netbox/<str:key>/<str:value>/',
         views.node_comparison_update_netbox,
         name='node_comparison_update_netbox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/update-proxmox/<str:key>/<str:value>/',
         views.node_comparison_update_proxmox,
         name='node_comparison_update_proxmox'),

    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/',
         views.vm_comparison_display,
         name='vm_comparison_display'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/create-netbox/',
         views.vm_comparison_create_netbox,
         name='vm_comparison_create_netbox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/create-proxmox/',
         views.vm_comparison_create_proxmox,
         name='vm_comparison_create_proxmox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/update-netbox/<str:key>/<str:value>/',
         views.vm_comparison_update_netbox,
         name='vm_comparison_update_netbox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/update-proxmox/<str:key>/<str:value>/',
         views.vm_comparison_update_proxmox,
         name='vm_comparison_update_proxmox'),

    path('virtual-machine-reference/add/', views.ProxmoxVirtualMachineReferenceEditView.as_view(),
         name='proxmoxvirtualmachinereference_add'),
    path('virtual-machine-reference/<int:pk>/edit/', views.ProxmoxVirtualMachineReferenceEditView.as_view(),
         name='proxmoxvirtualmachinereference_edit'),
    path('virtual-machine-reference/<int:pk>/delete/', views.ProxmoxVirtualMachineReferenceDeleteView.as_view(),
         name='proxmoxvirtualmachinereference_delete'),
]
