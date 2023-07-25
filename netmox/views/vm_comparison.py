from django.http import HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from dcim.models import Device
from netmox.choices import ProxmoxVirtualMachineTypeChoices
from netmox.proxmox_api.nodes import get_proxmox_virtual_machine
from netmox.proxmox_api.virtual_machines import create_lxc, create_qemu
from virtualization.models import VirtualMachine

from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.synchronization.virtualmachines import vm_property_comparers, VirtualMachinePropertyComparer, \
    get_vm_property_comparer_by_id, VirtualMachineComparison


def bulk_update_netbox_vm(connection, node_name, vmid):
    for comparer in vm_property_comparers:
        proxmox_value = comparer.get_proxmox_value(connection, node_name, vmid)
        netbox_value = comparer.get_netbox_value(connection, node_name, vmid)
        if not comparer.is_match(netbox_value, proxmox_value):
            comparer.update_netbox_value(connection, node_name, vmid, proxmox_value)


def bulk_update_proxmox_vm(connection, node_name, vmid):
    for comparer in vm_property_comparers:
        proxmox_value = comparer.get_proxmox_value(connection, node_name, vmid)
        netbox_value = comparer.get_netbox_value(connection, node_name, vmid)
        if not comparer.is_match(netbox_value, proxmox_value):
            comparer.update_proxmox_value(connection, node_name, vmid, netbox_value)


@require_GET
def vm_comparison_display_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    return render_vm_comparison(request, connection, node_name, vmid, True)


@require_POST
def vm_comparison_create_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    device = Device.objects.get(cluster=connection.cluster, name=node_name)
    vm = VirtualMachine(device=device, cluster=device.cluster, site=device.site)
    vm.save()
    ref = ProxmoxVirtualMachineReference(netbox_vm=vm, proxmox_vmid=vmid)
    ref.save()

    bulk_update_netbox_vm(connection, node_name, vmid)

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

    bulk_update_proxmox_vm(connection, node_name, vmid)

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

    bulk_update_netbox_vm(connection, node_name, vmid)

    return render_vm_comparison(request, connection, node_name, vmid, False)


@require_POST
def vm_comparison_bulk_update_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    bulk_update_proxmox_vm(connection, node_name, vmid)

    return render_vm_comparison(request, connection, node_name, vmid, False)


@require_POST
def vm_comparison_update_netbox_view(request, connection_pk: int, node_name: str, vmid: int, key: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    comparer: VirtualMachinePropertyComparer = get_vm_property_comparer_by_id(key)

    value = comparer.get_proxmox_value(connection, node_name, vmid)
    comparer.update_netbox_value(connection, node_name, vmid, value)

    return render_vm_comparison(request, connection, node_name, vmid, False)


@require_POST
def vm_comparison_update_proxmox_view(request, connection_pk: int, node_name: str, vmid: int, key: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    comparer: VirtualMachinePropertyComparer = get_vm_property_comparer_by_id(key)

    value = comparer.get_netbox_value(connection, node_name, vmid)
    comparer.update_proxmox_value(connection, node_name, vmid, value)

    return render_vm_comparison(request, connection, node_name, vmid, False)


def render_vm_comparison(request, connection, node_name, vmid, collapsed):
    netbox_vm_ref = ProxmoxVirtualMachineReference.find(connection.cluster, node_name, vmid)
    netbox_vm = netbox_vm_ref.netbox_vm if netbox_vm_ref is not None else None
    proxmox_vm = get_proxmox_virtual_machine(connection, node_name, vmid)

    vm_comparison = VirtualMachineComparison(vmid, netbox_vm, proxmox_vm)

    context = {
        "connection_pk": connection.pk,
        "node_name": node_name,
        "vm_comparison": vm_comparison,
        "collapsed": collapsed,
    }

    return render(request, 'netmox/inc/vm_comparison.html', context)
