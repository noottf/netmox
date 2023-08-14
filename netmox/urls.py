from django.urls import path
from netbox.views.generic import ObjectChangeLogView

from netmox.models import ProxmoxConnection
from netmox.views import NetmoxObjectChangeListView, QemuReferenceEditView, \
    QemuReferenceDeleteView, LxcReferenceEditView, LxcReferenceDeleteView, NetmoxObjectChangeView
from netmox.views.proxmoxconnection import ProxmoxConnectionView, ProxmoxConnectionListView, \
    ProxmoxConnectionEditView, ProxmoxConnectionDeleteView, ProxmoxConnectionComparisonView, \
    ProxmoxConnectionJobsView, proxmoxconnection_create_job_view
from netmox.views.node import node_comparison_display_view, node_comparison_create_netbox_view, \
    node_comparison_create_proxmox_view, node_comparison_bulk_update_netbox_view, \
    node_comparison_bulk_update_proxmox_view, node_comparison_update_netbox_view, node_comparison_update_proxmox_view, \
    node_comparison_remove_netbox_view, node_comparison_remove_proxmox_view
from netmox.views.lxc import lxc_comparison_display_view, lxc_comparison_create_netbox_view, \
    lxc_comparison_create_proxmox_view, lxc_comparison_remove_netbox_view, lxc_comparison_remove_proxmox_view, \
    lxc_comparison_bulk_update_netbox_view, lxc_comparison_bulk_update_proxmox_view, \
    lxc_comparison_update_netbox_view, lxc_comparison_update_proxmox_view
from netmox.views.qemu import qemu_comparison_display_view, qemu_comparison_create_netbox_view, \
    qemu_comparison_create_proxmox_view, qemu_comparison_remove_netbox_view, qemu_comparison_remove_proxmox_view, \
    qemu_comparison_bulk_update_netbox_view, qemu_comparison_bulk_update_proxmox_view, \
    qemu_comparison_update_netbox_view, qemu_comparison_update_proxmox_view

urlpatterns = [
    # Proxmox connection
    path('connections/',
         ProxmoxConnectionListView.as_view(),
         name='proxmoxconnection_list'),
    path('connections/add/',
         ProxmoxConnectionEditView.as_view(),
         name='proxmoxconnection_add'),
    path('connections/<int:pk>/',
         ProxmoxConnectionView.as_view(),
         name='proxmoxconnection'),
    path('connections/<int:pk>/edit/',
         ProxmoxConnectionEditView.as_view(),
         name='proxmoxconnection_edit'),
    path('connections/<int:pk>/delete/',
         ProxmoxConnectionDeleteView.as_view(),
         name='proxmoxconnection_delete'),
    path('connections/<int:pk>/changelog/',
         ObjectChangeLogView.as_view(),
         name='proxmoxconnection_changelog',
         kwargs={'model': ProxmoxConnection}),
    path('connections/<int:pk>/comparison/',
         ProxmoxConnectionComparisonView.as_view(),
         name='proxmoxconnection_comparison'),
    path('connections/<int:pk>/jobs/',
         ProxmoxConnectionJobsView.as_view(),
         name='proxmoxconnection_jobs'),

    path('htmx/connections/<int:connection_pk>/jobs/enqueue/',
         proxmoxconnection_create_job_view,
         name='proxmoxconnection_jobs_enqueue'),

    # Node comparison
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/',
         node_comparison_display_view,
         name='node_comparison_display'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/create-netbox/',
         node_comparison_create_netbox_view,
         name='node_comparison_create_netbox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/create-proxmox/',
         node_comparison_create_proxmox_view,
         name='node_comparison_create_proxmox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/remove-netbox/',
         node_comparison_remove_netbox_view,
         name='node_comparison_remove_netbox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/remove-proxmox/',
         node_comparison_remove_proxmox_view,
         name='node_comparison_remove_proxmox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/bulk-update-netbox/',
         node_comparison_bulk_update_netbox_view,
         name='node_comparison_bulk_update_netbox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/bulk-update-proxmox/',
         node_comparison_bulk_update_proxmox_view,
         name='node_comparison_bulk_update_proxmox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/update-netbox/<str:key>/<str:value>/',
         node_comparison_update_netbox_view,
         name='node_comparison_update_netbox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/update-proxmox/<str:key>/<str:value>/',
         node_comparison_update_proxmox_view,
         name='node_comparison_update_proxmox'),

    # LXC comparison
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/lxc/<int:vmid>/',
         lxc_comparison_display_view,
         name='lxc_comparison_display'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/lxc/<int:vmid>/create-netbox/',
         lxc_comparison_create_netbox_view,
         name='lxc_comparison_create_netbox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/lxc/<int:vmid>/create-proxmox/',
         lxc_comparison_create_proxmox_view,
         name='lxc_comparison_create_proxmox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/lxc/<int:vmid>/remove-netbox/',
         lxc_comparison_remove_netbox_view,
         name='lxc_comparison_remove_netbox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/lxc/<int:vmid>/remove-proxmox/',
         lxc_comparison_remove_proxmox_view,
         name='lxc_comparison_remove_proxmox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/lxc/<int:vmid>/bulk-update-netbox/',
         lxc_comparison_bulk_update_netbox_view,
         name='lxc_comparison_bulk_update_netbox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/lxc/<int:vmid>/bulk-update-proxmox/',
         lxc_comparison_bulk_update_proxmox_view,
         name='lxc_comparison_bulk_update_proxmox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/lxc/<int:vmid>/update-netbox/<str:key>/',
         lxc_comparison_update_netbox_view,
         name='lxc_comparison_update_netbox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/lxc/<int:vmid>/update-proxmox/<str:key>/',
         lxc_comparison_update_proxmox_view,
         name='lxc_comparison_update_proxmox'),

    # QEMU comparison
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/qemu/<int:vmid>/',
         qemu_comparison_display_view,
         name='qemu_comparison_display'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/qemu/<int:vmid>/create-netbox/',
         qemu_comparison_create_netbox_view,
         name='qemu_comparison_create_netbox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/qemu/<int:vmid>/create-proxmox/',
         qemu_comparison_create_proxmox_view,
         name='qemu_comparison_create_proxmox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/qemu/<int:vmid>/remove-netbox/',
         qemu_comparison_remove_netbox_view,
         name='qemu_comparison_remove_netbox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/qemu/<int:vmid>/remove-proxmox/',
         qemu_comparison_remove_proxmox_view,
         name='qemu_comparison_remove_proxmox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/qemu/<int:vmid>/bulk-update-netbox/',
         qemu_comparison_bulk_update_netbox_view,
         name='qemu_comparison_bulk_update_netbox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/qemu/<int:vmid>/bulk-update-proxmox/',
         qemu_comparison_bulk_update_proxmox_view,
         name='qemu_comparison_bulk_update_proxmox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/qemu/<int:vmid>/update-netbox/<str:key>/',
         qemu_comparison_update_netbox_view,
         name='qemu_comparison_update_netbox'),
    path('htmx/connections/<int:connection_pk>/node/<str:node_name>/qemu/<int:vmid>/update-proxmox/<str:key>/',
         qemu_comparison_update_proxmox_view,
         name='qemu_comparison_update_proxmox'),

    # LXC reference
    path('lxc-reference/add/',
         LxcReferenceEditView.as_view(),
         name='lxcreference_add'),
    path('lxc-reference/<int:pk>/edit/',
         LxcReferenceEditView.as_view(),
         name='lxcreference_edit'),
    path('lxc-reference/<int:pk>/delete/',
         LxcReferenceDeleteView.as_view(),
         name='lxcreference_delete'),

    # QEMU reference
    path('qemu-reference/add/',
         QemuReferenceEditView.as_view(),
         name='qemureference_add'),
    path('qemu-reference/<int:pk>/edit/',
         QemuReferenceEditView.as_view(),
         name='qemureference_edit'),
    path('qemu-reference/<int:pk>/delete/',
         QemuReferenceDeleteView.as_view(),
         name='qemureference_delete'),

    # Changes
    path('history/',
         NetmoxObjectChangeListView.as_view(),
         name='netmoxobjectchange_list'),
    path('history/<int:pk>/',
         NetmoxObjectChangeView.as_view(),
         name='netmoxobjectchange')
]
