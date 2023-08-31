from django.contrib.auth.models import User

from dcim.models import Device
from netmox.choices import NetmoxObjectChangeActionChoices, NetmoxObjectChangePlatformChoices, \
    NetmoxObjectChangeTypeChoices
from netmox.models import ProxmoxConnection, NetmoxObjectChange, LxcReference, QemuReference
from netmox.synchronization.lxc.actions import delete_netbox_lxc
from netmox.synchronization.nodes import get_node_property_comparer_by_id, node_property_comparers
from netmox.synchronization.qemu.actions import delete_netbox_qemu
from virtualization.models import VirtualMachine


def create_netbox_node(user: User, connection: ProxmoxConnection, node_name: str):
    Device.objects.create(cluster=connection.cluster, site=connection.cluster.site, name=node_name,
                          device_role=connection.device_role, device_type=connection.device_type)

    changes = {}

    for comparer in node_property_comparers:
        proxmox_value = comparer.get_proxmox_value(connection, node_name)
        comparer.update_netbox_value(connection, node_name, proxmox_value)
        changes[comparer.id] = proxmox_value

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_CREATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_NODE,
        changed_object=node_name,
        changes=changes
    ).save()


def delete_netbox_node(user: User, connection: ProxmoxConnection, node_name: str):
    device = Device.objects.get(cluster=connection.cluster, name=node_name)

    lxc: LxcReference
    for lxc in LxcReference.objects.filter(netbox_vm__device=device):
        delete_netbox_lxc(user, connection, node_name, lxc.proxmox_vmid)

    qemu: QemuReference
    for qemu in QemuReference.objects.filter(netbox_vm__device=device):
        delete_netbox_qemu(user, connection, node_name, qemu.proxmox_vmid)

    device.delete()

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_DELETE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_QEMU,
        changed_object=node_name,
        changes={}
    ).save()


def bulk_update_netbox_node(user: User, connection: ProxmoxConnection, node_name: str):
    changes = {}

    for comparer in node_property_comparers:
        proxmox_value = comparer.get_proxmox_value(connection, node_name)
        netbox_value = comparer.get_netbox_value(connection, node_name)
        if not comparer.is_match(netbox_value, proxmox_value):
            comparer.update_netbox_value(connection, node_name, proxmox_value)
            changes[comparer.id] = proxmox_value

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_NODE,
        changed_object=node_name,
        changes=changes
    ).save()


def bulk_update_proxmox_node(user: User, connection: ProxmoxConnection, node_name: str):
    changes = {}

    for comparer in node_property_comparers:
        proxmox_value = comparer.get_proxmox_value(connection, node_name)
        netbox_value = comparer.get_netbox_value(connection, node_name)
        if not comparer.is_match(netbox_value, proxmox_value):
            comparer.update_proxmox_value(connection, node_name, netbox_value)
            changes[comparer.id] = netbox_value

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_PROXMOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_NODE,
        changed_object=node_name,
        changes=changes
    ).save()


def update_netbox_node(user: User, connection: ProxmoxConnection, node_name: str, key: str):
    comparer = get_node_property_comparer_by_id(key)

    value = comparer.get_proxmox_value(connection, node_name)
    comparer.update_netbox_value(connection, node_name, value)

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_NETBOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_NODE,
        changed_object=node_name,
        changes={key: value}
    ).save()


def update_proxmox_node(user: User, connection: ProxmoxConnection, node_name: str, key: str):
    comparer = get_node_property_comparer_by_id(key)

    value = comparer.get_netbox_value(connection, node_name)
    comparer.update_proxmox_value(connection, node_name, value)

    NetmoxObjectChange(
        user=user,
        connection=connection,
        action=NetmoxObjectChangeActionChoices.ACTION_UPDATE,
        platform=NetmoxObjectChangePlatformChoices.PLATFORM_PROXMOX,
        changed_object_type=NetmoxObjectChangeTypeChoices.TYPE_NODE,
        changed_object=node_name,
        changes={key: value}
    ).save()
