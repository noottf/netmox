from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from dcim.models import Device
from netmox.choices import ProxmoxVirtualMachineTypeChoices, NetmoxObjectChangeActionChoices, \
    NetmoxObjectChangeTypeChoices, NetmoxObjectChangePlatformChoices
from netmox.proxmox_api.nodes import get_proxmox_virtual_machine
from netmox.proxmox_api.virtual_machines import create_lxc, create_qemu
from virtualization.models import VirtualMachine

from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference, NetmoxObjectChange
from netmox.synchronization.virtualmachines import vm_property_comparers, VirtualMachinePropertyComparer, \
    get_vm_property_comparer_by_id, VirtualMachineComparison


@require_GET
def vm_comparison_display_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    return render_vm_comparison(request, connection, node_name, vmid, True)


@require_POST
def vm_comparison_create_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    virtualization_type = get_proxmox_virtual_machine(connection, node_name, vmid).virtualization_type

    device = Device.objects.get(cluster=connection.cluster, name=node_name)
    vm = VirtualMachine(device=device, cluster=device.cluster, site=device.site)
    vm.save()
    ref = ProxmoxVirtualMachineReference(netbox_vm=vm, proxmox_vmid=vmid, virtualization_type=virtualization_type)
    ref.save()

    changes = {}

    for comparer in vm_property_comparers:
        proxmox_value = comparer.get_proxmox_value(connection, node_name, vmid)
        comparer.update_netbox_value(connection, node_name, vmid, proxmox_value)
        changes[comparer.id] = proxmox_value

    NetmoxObjectChange(
        user=request.user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_CREATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_VM,
        changed_object=vmid,
        changes=changes
    ).save()

    return render_vm_comparison(request, connection, node_name, vmid, False)


@require_POST
def vm_comparison_create_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    ref = ProxmoxVirtualMachineReference.find(connection.cluster, node_name, vmid)

    if ref.virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_LXC:
        create_lxc(connection, node_name, vmid, ref.netbox_vm.name)
    elif ref.virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_QEMU:
        create_qemu(connection, node_name, vmid, ref.netbox_vm.name)
    else:
        raise ValueError(f"Cannot create vm with vmid '{vmid}': '{ref.virtualization_type}' is not a known \
            virtualization type.")

    changes = {}

    for comparer in vm_property_comparers:
        netbox_value = comparer.get_netbox_value(connection, node_name, vmid)
        comparer.update_proxmox_value(connection, node_name, vmid, netbox_value)
        changes[comparer.id] = netbox_value

    NetmoxObjectChange(
        user=request.user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_CREATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_PROXMOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_VM,
        changed_object=vmid,
        changes=changes
    ).save()

    return render_vm_comparison(request, connection, node_name, vmid, False)


@require_POST
def vm_comparison_remove_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    ref = ProxmoxVirtualMachineReference.find(connection.cluster, node_name, vmid)
    vm = ref.netbox_vm
    ref.delete()
    vm.delete()

    return HttpResponse("")


@require_POST
def vm_comparison_remove_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo

    return HttpResponse("")


@require_POST
def vm_comparison_bulk_update_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    changes = {}

    for comparer in vm_property_comparers:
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
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_VM,
        changed_object=vmid,
        changes=changes
    ).save()

    return render_vm_comparison(request, connection, node_name, vmid, False)


@require_POST
def vm_comparison_bulk_update_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    changes = {}

    for comparer in vm_property_comparers:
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
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_VM,
        changed_object=vmid,
        changes=changes
    ).save()

    return render_vm_comparison(request, connection, node_name, vmid, False)


@require_POST
def vm_comparison_update_netbox_view(request, connection_pk: int, node_name: str, vmid: int, key: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    comparer: VirtualMachinePropertyComparer = get_vm_property_comparer_by_id(key)

    value = comparer.get_proxmox_value(connection, node_name, vmid)
    comparer.update_netbox_value(connection, node_name, vmid, value)

    NetmoxObjectChange(
        user=request.user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_VM,
        changed_object=vmid,
        changes={key: value}
    ).save()

    return render_vm_comparison(request, connection, node_name, vmid, False)


@require_POST
def vm_comparison_update_proxmox_view(request, connection_pk: int, node_name: str, vmid: int, key: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    comparer: VirtualMachinePropertyComparer = get_vm_property_comparer_by_id(key)

    value = comparer.get_netbox_value(connection, node_name, vmid)
    comparer.update_proxmox_value(connection, node_name, vmid, value)

    NetmoxObjectChange(
        user=request.user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_PROXMOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_VM,
        changed_object=vmid,
        changes={key: value}
    ).save()

    return render_vm_comparison(request, connection, node_name, vmid, False)


def render_vm_comparison(request, connection, node_name, vmid, collapsed):
    vm_comparison = VirtualMachineComparison(connection, node_name, vmid)

    context = {
        "connection_pk": connection.pk,
        "node_name": node_name,
        "vm_comparison": vm_comparison,
        "collapsed": collapsed,
    }

    return render(request, 'netmox/inc/vm_comparison.html', context)
