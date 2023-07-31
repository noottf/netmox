from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from netmox.models import ProxmoxConnection
from netmox.synchronization.nodes import NodePropertyComparer, get_node_property_comparer_by_id


@require_GET
def node_comparison_display_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_create_netbox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_create_proxmox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_remove_netbox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_remove_proxmox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_bulk_update_netbox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_bulk_update_proxmox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_update_netbox_view(request, connection_pk: int, node_name: str, key: str, value: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    comparer: NodePropertyComparer = get_node_property_comparer_by_id(key)
    comparer.update_netbox(connection, node_name, value)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_update_proxmox_view(request, connection_pk: int, node_name: str, key: str, value: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    comparer: NodePropertyComparer = get_node_property_comparer_by_id(key)
    comparer.update_proxmox(connection, node_name, value)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)

