from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from dcim.models import Device
from netmox.models import ProxmoxConnection
from netmox.proxmox_api.nodes import get_proxmox_node
from netmox.synchronization.nodes import NodePropertyComparer, get_node_property_comparer_by_id, NodeComparison, actions


@require_GET
def node_comparison_display_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    return render_node_comparison(request, connection, node_name)


@require_POST
def node_comparison_create_netbox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.create_netbox_node(request.user, connection, node_name)

    return render_node_comparison(request, connection, node_name)


@require_POST
def node_comparison_remove_netbox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.delete_netbox_node(request.user, connection, node_name)

    return render_node_comparison(request, connection, node_name)


@require_POST
def node_comparison_bulk_update_netbox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.bulk_update_netbox_node(request.user, connection, node_name)

    return render_node_comparison(request, connection, node_name)


@require_POST
def node_comparison_bulk_update_proxmox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.bulk_update_proxmox_node(request.user, connection, node_name)

    return render_node_comparison(request, connection, node_name)


@require_POST
def node_comparison_update_netbox_view(request, connection_pk: int, node_name: str, key: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.update_netbox_node(request.user, connection, node_name, key)

    return render_node_comparison(request, connection, node_name)


@require_POST
def node_comparison_update_proxmox_view(request, connection_pk: int, node_name: str, key: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.update_proxmox_node(request.user, connection, node_name, key)

    return render_node_comparison(request, connection, node_name)


def render_node_comparison(request, connection, node_name):
    netbox_node = Device.objects.get(cluster=connection.cluster, name=node_name)
    proxmox_node = get_proxmox_node(connection, node_name)

    comparison = NodeComparison(connection, netbox_node, proxmox_node, node_name)

    context = {
        "connection_pk": connection.pk,
        "node_name": node_name,
        "node_comparison": comparison,
    }

    return render(request, 'netmox/inc/node_comparison.html', context)