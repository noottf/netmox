from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from netmox.synchronization.qemu import QemuComparison
from netmox.synchronization.qemu import actions
from netmox.models import ProxmoxConnection


@require_GET
def qemu_comparison_display_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    return render_qemu_comparison(request, connection, node_name, vmid, True)


@require_POST
def qemu_comparison_create_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.create_netbox_qemu(request.user, connection, node_name, vmid)

    return render_qemu_comparison(request, connection, node_name, vmid, False)


@require_POST
def qemu_comparison_create_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.create_proxmox_qemu(request.user, connection, node_name, vmid)

    return render_qemu_comparison(request, connection, node_name, vmid, False)


@require_POST
def qemu_comparison_remove_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.delete_netbox_qemu(request.user, connection, node_name, vmid)

    return HttpResponse("")


@require_POST
def qemu_comparison_remove_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.delete_proxmox_qemu(request.user, connection, node_name, vmid)

    return HttpResponse("")


@require_POST
def qemu_comparison_bulk_update_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.bulk_update_netbox_qemu(request.user, connection, node_name, vmid)

    return render_qemu_comparison(request, connection, node_name, vmid, False)


@require_POST
def qemu_comparison_bulk_update_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.bulk_update_proxmox_qemu(request.user, connection, node_name, vmid)

    return render_qemu_comparison(request, connection, node_name, vmid, False)


@require_POST
def qemu_comparison_update_netbox_view(request, connection_pk: int, node_name: str, vmid: int, key: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.update_netbox_qemu(request.user, connection, node_name, vmid, key)

    return render_qemu_comparison(request, connection, node_name, vmid, False)


@require_POST
def qemu_comparison_update_proxmox_view(request, connection_pk: int, node_name: str, vmid: int, key: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    actions.update_proxmox_qemu(request.user, connection, node_name, vmid, key)

    return render_qemu_comparison(request, connection, node_name, vmid, False)


def render_qemu_comparison(request, connection, node_name, vmid, collapsed):
    comparison = QemuComparison(connection, node_name, vmid)

    context = {
        "connection_pk": connection.pk,
        "node_name": node_name,
        "qemu_comparison": comparison,
        "collapsed": collapsed,
    }

    return render(request, 'netmox/inc/qemu_comparison.html', context)
