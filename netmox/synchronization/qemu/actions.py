from django.contrib.auth.models import User

from dcim.models import Device
from netmox.proxmox_api.virtual_machines import create_qemu
from virtualization.models import VirtualMachine

from netmox.choices import NetmoxObjectChangeActionChoices, NetmoxObjectChangePlatformChoices, \
    NetmoxObjectChangeTypeChoices
from netmox.synchronization.qemu import get_qemu_property_comparer_by_id, qemu_property_comparers
from netmox.models import QemuReference, NetmoxObjectChange, ProxmoxConnection


def create_netbox_qemu(user: User, connection: ProxmoxConnection, node_name: str, vmid: int):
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
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_CREATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes=changes
    ).save()


def create_proxmox_qemu(user: User, connection: ProxmoxConnection, node_name: str, vmid: int):
    ref = QemuReference.find(connection.cluster, node_name, vmid)
    create_qemu(connection, node_name, vmid, ref.netbox_vm.name)
    changes = {}

    for comparer in qemu_property_comparers:
        netbox_value = comparer.get_netbox_value(connection, node_name, vmid)
        comparer.update_proxmox_value(connection, node_name, vmid, netbox_value)
        changes[comparer.id] = netbox_value

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_CREATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_PROXMOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes=changes
    ).save()


def delete_netbox_qemu(user: User, connection: ProxmoxConnection, node_name: str, vmid: int):
    ref = QemuReference.find(connection.cluster, node_name, vmid)
    vm = ref.netbox_vm
    ref.delete()
    vm.delete()

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_DELETE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes={}
    ).save()


def delete_proxmox_qemu(user: User, connection: ProxmoxConnection, node_name: str, vmid: int):
    # todo

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_DELETE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_PROXMOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes={}
    ).save()


def bulk_update_netbox_qemu(user: User, connection: ProxmoxConnection, node_name: str, vmid: int):
    changes = {}

    for comparer in qemu_property_comparers:
        proxmox_value = comparer.get_proxmox_value(connection, node_name, vmid)
        netbox_value = comparer.get_netbox_value(connection, node_name, vmid)
        if not comparer.is_match(netbox_value, proxmox_value):
            comparer.update_netbox_value(connection, node_name, vmid, proxmox_value)
            changes[comparer.id] = proxmox_value

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes=changes
    ).save()


def bulk_update_proxmox_qemu(user: User, connection: ProxmoxConnection, node_name: str, vmid: int):
    changes = {}

    for comparer in qemu_property_comparers:
        proxmox_value = comparer.get_proxmox_value(connection, node_name, vmid)
        netbox_value = comparer.get_netbox_value(connection, node_name, vmid)
        if not comparer.is_match(netbox_value, proxmox_value):
            comparer.update_proxmox_value(connection, node_name, vmid, netbox_value)
            changes[comparer.id] = netbox_value

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_PROXMOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes=changes
    ).save()


def update_netbox_qemu(user: User, connection: ProxmoxConnection, node_name: str, vmid: int, key: str):
    comparer = get_qemu_property_comparer_by_id(key)

    value = comparer.get_proxmox_value(connection, node_name, vmid)
    comparer.update_netbox_value(connection, node_name, vmid, value)

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes={key: value}
    ).save()


def update_proxmox_qemu(user: User, connection: ProxmoxConnection, node_name: str, vmid: int, key: str):
    comparer = get_qemu_property_comparer_by_id(key)

    value = comparer.get_netbox_value(connection, node_name, vmid)
    comparer.update_proxmox_value(connection, node_name, vmid, value)

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_PROXMOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=vmid,
        changes={key: value}
    ).save()