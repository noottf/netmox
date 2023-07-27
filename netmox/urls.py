from django.urls import path
from netbox.views.generic import ObjectChangeLogView

from netmox.models import ProxmoxConnection
from netmox.views import ProxmoxConnectionListView, ProxmoxConnectionEditView, ProxmoxConnectionView, \
    ProxmoxConnectionDeleteView, ProxmoxClusterComparisonView, ProxmoxVirtualMachineReferenceEditView, \
    ProxmoxVirtualMachineReferenceDeleteView, NetmoxObjectChangeListView
from netmox.views.node_comparison import node_comparison_display_view, node_comparison_create_netbox_view, \
    node_comparison_create_proxmox_view, node_comparison_bulk_update_netbox_view, \
    node_comparison_bulk_update_proxmox_view, node_comparison_update_netbox_view, node_comparison_update_proxmox_view, \
    node_comparison_remove_netbox_view, node_comparison_remove_proxmox_view
from netmox.views.vm_comparison import vm_comparison_create_netbox_view, vm_comparison_bulk_update_proxmox_view, \
    vm_comparison_bulk_update_netbox_view, vm_comparison_create_proxmox_view, vm_comparison_display_view, \
    vm_comparison_update_netbox_view, vm_comparison_update_proxmox_view, vm_comparison_remove_netbox_view, \
    vm_comparison_remove_proxmox_view

urlpatterns = [
    # Proxmox connection
    path('connection/',
         ProxmoxConnectionListView.as_view(),
         name='proxmoxconnection_list'),
    path('connection/add/',
         ProxmoxConnectionEditView.as_view(),
         name='proxmoxconnection_add'),
    path('connection/<int:pk>/',
         ProxmoxConnectionView.as_view(),
         name='proxmoxconnection'),
    path('connection/<int:pk>/edit/',
         ProxmoxConnectionEditView.as_view(),
         name='proxmoxconnection_edit'),
    path('connection/<int:pk>/delete/',
         ProxmoxConnectionDeleteView.as_view(),
         name='proxmoxconnection_delete'),
    path('connection/<int:pk>/changelog/',
         ObjectChangeLogView.as_view(),
         name='proxmoxconnection_changelog',
         kwargs={'model': ProxmoxConnection}),
    path('connection/<int:pk>/comparison/',
         ProxmoxClusterComparisonView.as_view(),
         name='proxmoxconnection_comparison'),

    # Node comparison
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/',
         node_comparison_display_view,
         name='node_comparison_display'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/create-netbox/',
         node_comparison_create_netbox_view,
         name='node_comparison_create_netbox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/create-proxmox/',
         node_comparison_create_proxmox_view,
         name='node_comparison_create_proxmox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/remove-netbox/',
         node_comparison_remove_netbox_view,
         name='node_comparison_remove_netbox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/remove-proxmox/',
         node_comparison_remove_proxmox_view,
         name='node_comparison_remove_proxmox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/bulk-update-netbox/',
         node_comparison_bulk_update_netbox_view,
         name='node_comparison_bulk_update_netbox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/bulk-update-proxmox/',
         node_comparison_bulk_update_proxmox_view,
         name='node_comparison_bulk_update_proxmox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/update-netbox/<str:key>/<str:value>/',
         node_comparison_update_netbox_view,
         name='node_comparison_update_netbox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/update-proxmox/<str:key>/<str:value>/',
         node_comparison_update_proxmox_view,
         name='node_comparison_update_proxmox'),

    # VM comparison
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/',
         vm_comparison_display_view,
         name='vm_comparison_display'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/create-netbox/',
         vm_comparison_create_netbox_view,
         name='vm_comparison_create_netbox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/create-proxmox/',
         vm_comparison_create_proxmox_view,
         name='vm_comparison_create_proxmox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/remove-netbox/',
         vm_comparison_remove_netbox_view,
         name='vm_comparison_remove_netbox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/remove-proxmox/',
         vm_comparison_remove_proxmox_view,
         name='vm_comparison_remove_proxmox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/bulk-update-netbox/',
         vm_comparison_bulk_update_netbox_view,
         name='vm_comparison_bulk_update_netbox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/bulk-update-proxmox/',
         vm_comparison_bulk_update_proxmox_view,
         name='vm_comparison_bulk_update_proxmox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/update-netbox/<str:key>/',
         vm_comparison_update_netbox_view,
         name='vm_comparison_update_netbox'),
    path('htmx/connection/<int:connection_pk>/node/<str:node_name>/vm/<int:vmid>/update-proxmox/<str:key>/',
         vm_comparison_update_proxmox_view,
         name='vm_comparison_update_proxmox'),

    # VM reference
    path('virtual-machine-reference/add/',
         ProxmoxVirtualMachineReferenceEditView.as_view(),
         name='proxmoxvirtualmachinereference_add'),
    path('virtual-machine-reference/<int:pk>/edit/',
         ProxmoxVirtualMachineReferenceEditView.as_view(),
         name='proxmoxvirtualmachinereference_edit'),
    path('virtual-machine-reference/<int:pk>/delete/',
         ProxmoxVirtualMachineReferenceDeleteView.as_view(),
         name='proxmoxvirtualmachinereference_delete'),

    # Changes
    path('history',
         NetmoxObjectChangeListView.as_view(),
         name='history'),
]
