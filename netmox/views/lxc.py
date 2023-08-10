from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from netmox.synchronization.lxc import LxcComparison
from netmox.synchronization.lxc import actions
from netmox.models import ProxmoxConnection


@require_GET
def lxc_comparison_display_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    return render_lxc_comparison(request, connection, node_name, vmid, True)


@require_POST
def lxc_comparison_create_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.create_netbox_lxc(request.user, connection, node_name, vmid)

    return render_lxc_comparison(request, connection, node_name, vmid, False)


@require_POST
def lxc_comparison_create_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.create_proxmox_lxc(request.user, connection, node_name, vmid)

    return render_lxc_comparison(request, connection, node_name, vmid, False)


@require_POST
def lxc_comparison_remove_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.delete_netbox_lxc(request.user, connection, node_name, vmid)

    return HttpResponse("")


@require_POST
def lxc_comparison_remove_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.delete_proxmox_lxc(request.user, connection, node_name, vmid)

    return HttpResponse("")


@require_POST
def lxc_comparison_bulk_update_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.bulk_update_netbox_lxc(request.user, connection, node_name, vmid)

    return render_lxc_comparison(request, connection, node_name, vmid, False)


@require_POST
def lxc_comparison_bulk_update_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.bulk_update_proxmox_lxc(request.user, connection, node_name, vmid)

    return render_lxc_comparison(request, connection, node_name, vmid, False)


@require_POST
def lxc_comparison_update_netbox_view(request, connection_pk: int, node_name: str, vmid: int, key: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.update_netbox_lxc(request.user, connection, node_name, vmid, key)

    return render_lxc_comparison(request, connection, node_name, vmid, False)


@require_POST
def lxc_comparison_update_proxmox_view(request, connection_pk: int, node_name: str, vmid: int, key: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.update_proxmox_lxc(request.user, connection, node_name, vmid, key)

    return render_lxc_comparison(request, connection, node_name, vmid, False)


def render_lxc_comparison(request, connection, node_name, vmid, collapsed):
    comparison = LxcComparison(connection, node_name, vmid)

    context = {
        "connection_pk": connection.pk,
        "node_name": node_name,
        "lxc_comparison": comparison,
        "collapsed": collapsed,
    }

    return render(request, 'netmox/inc/lxc_comparison.html', context)
