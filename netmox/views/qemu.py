from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from dcim.models import Device
from netmox.choices import NetmoxObjectChangeActionChoices, NetmoxObjectChangeTypeChoices, \
    NetmoxObjectChangePlatformChoices
from netmox.models import ProxmoxConnection, NetmoxObjectChange, QemuReference
from netmox.proxmox_api.virtual_machines import create_qemu
from netmox.synchronization.qemu import QemuComparison, qemu_property_comparers, get_qemu_property_comparer_by_id
from virtualization.models import VirtualMachine


@require_GET
def qemu_comparison_display_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    return render_qemu_comparison(request, connection, node_name, vmid, True)


@require_POST
def qemu_comparison_create_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    vm_name = get_qemu_property_comparer_by_id('name').get_proxmox_value(connection, node_name, vmid)
    vm = VirtualMachine.objects.filter(cluster=connection.cluster, name=vm_name).first()

    if vm is None:
        device = Device.objects.get(cluster=connection.cluster, name=node_name)
        vm = VirtualMachine(cluster=connection.cluster, name=vm_name, site=device.site, device=device)
    vm.save()

    ref = QemuReference(netbox_vm=vm, proxmox_vmid=vmid)
    ref.save()

    changes = {}

    for comparer in qemu_property_comparers:
        proxmox_value = comparer.get_proxmox_value(connection, node_name, vmid)
        comparer.update_netbox_value(connection, node_name, vmid, proxmox_value)
        changes[comparer.id] = proxmox_value

    NetmoxObjectChange(
        user=request.user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_CREATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes=changes
    ).save()

    return render_qemu_comparison(request, connection, node_name, vmid, False)


@require_POST
def qemu_comparison_create_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    ref = QemuReference.find(connection.cluster, node_name, vmid)
    create_qemu(connection, node_name, vmid, ref.netbox_vm.name)
    changes = {}

    for comparer in qemu_property_comparers:
        netbox_value = comparer.get_netbox_value(connection, node_name, vmid)
        comparer.update_proxmox_value(connection, node_name, vmid, netbox_value)
        changes[comparer.id] = netbox_value

    NetmoxObjectChange(
        user=request.user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_CREATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_PROXMOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes=changes
    ).save()

    return render_qemu_comparison(request, connection, node_name, vmid, False)


@require_POST
def qemu_comparison_remove_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    ref = QemuReference.find(connection.cluster, node_name, vmid)
    vm = ref.netbox_vm
    ref.delete()
    vm.delete()

    NetmoxObjectChange(
        user=request.user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_DELETE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes={}
    ).save()

    return HttpResponse("")


@require_POST
def qemu_comparison_remove_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo

    NetmoxObjectChange(
        user=request.user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_DELETE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_PROXMOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes={}
    ).save()

    return HttpResponse("")


@require_POST
def qemu_comparison_bulk_update_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    changes = {}

    for comparer in qemu_property_comparers:
        proxmox_value = comparer.get_proxmox_value(connection, node_name, vmid)
        netbox_value = comparer.get_netbox_value(connection, node_name, vmid)
        if not comparer.is_match(netbox_value, proxmox_value):
            comparer.update_netbox_value(connection, node_name, vmid, proxmox_value)
            changes[comparer.id] = proxmox_value

    NetmoxObjectChange(
        user=request.user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes=changes
    ).save()

    return render_qemu_comparison(request, connection, node_name, vmid, False)


@require_POST
def qemu_comparison_bulk_update_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    changes = {}

    for comparer in qemu_property_comparers:
        proxmox_value = comparer.get_proxmox_value(connection, node_name, vmid)
        netbox_value = comparer.get_netbox_value(connection, node_name, vmid)
        if not comparer.is_match(netbox_value, proxmox_value):
            comparer.update_proxmox_value(connection, node_name, vmid, netbox_value)
            changes[comparer.id] = netbox_value

    NetmoxObjectChange(
        user=request.user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_PROXMOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes=changes
    ).save()

    return render_qemu_comparison(request, connection, node_name, vmid, False)


@require_POST
def qemu_comparison_update_netbox_view(request, connection_pk: int, node_name: str, vmid: int, key: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    comparer = get_qemu_property_comparer_by_id(key)

    value = comparer.get_proxmox_value(connection, node_name, vmid)
    comparer.update_netbox_value(connection, node_name, vmid, value)

    NetmoxObjectChange(
        user=request.user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes={key: value}
    ).save()

    return render_qemu_comparison(request, connection, node_name, vmid, False)


@require_POST
def qemu_comparison_update_proxmox_view(request, connection_pk: int, node_name: str, vmid: int, key: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    comparer = get_qemu_property_comparer_by_id(key)

    value = comparer.get_netbox_value(connection, node_name, vmid)
    comparer.update_proxmox_value(connection, node_name, vmid, value)

    NetmoxObjectChange(
        user=request.user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_PROXMOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes={key: value}
    ).save()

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
