from typing import List, Optional
from dataclasses import dataclass

from virtualization.models import VirtualMachine

from netmox.comparison import ComparedAttribute, Issue
from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.choices import ProxmoxVirtualMachineTypeChoices
from netmox.proxmox import nodes
from netmox.proxmox.nodes import ProxmoxVirtualMachine


@dataclass
class VirtualMachineComparison:
    vmid: int
    attribute_list: List[ComparedAttribute]
    issue: Issue


def compare_vm_lists(connection: ProxmoxConnection):
    netbox_vm_list: List[VirtualMachine] = list(VirtualMachine.objects.filter(cluster=connection.cluster))
    proxmox_vm_list: List[ProxmoxVirtualMachine] = nodes.get_vms(connection)

    netbox_vm_dict = {ProxmoxVirtualMachineReference.from_netbox_vm(vm).proxmox_vmid: vm for vm in netbox_vm_list}
    proxmox_vm_dict = {vm.vmid: vm for vm in proxmox_vm_list}

    vmids = list(set(netbox_vm_dict.keys()) | set(proxmox_vm_dict.keys()))
    vmids.sort()

    comparison_list: List[VirtualMachineComparison] = []

    for vmid in vmids:
        new_comparison = compare_vms(vmid, netbox_vm_dict.get(vmid), proxmox_vm_dict.get(vmid))
        comparison_list.append(new_comparison)

    return comparison_list


def compare_vms(
        vmid: int,
        netbox_vm: Optional[VirtualMachine],
        proxmox_vm: Optional[ProxmoxVirtualMachine]
) -> VirtualMachineComparison:
    vm_comparison = VirtualMachineComparison(vmid=vmid, attribute_list=[], issue=Issue.NONE)

    if netbox_vm is None:
        vm_comparison.issue = Issue.NETBOX_MISSING
    elif proxmox_vm is None:
        vm_comparison.issue = Issue.PROXMOX_MISSING

    vm_comparison.attribute_list.append(compare_name(netbox_vm, proxmox_vm))
    vm_comparison.attribute_list.append(compare_node(netbox_vm, proxmox_vm))
    vm_comparison.attribute_list.append(compare_type(netbox_vm, proxmox_vm))
    vm_comparison.attribute_list.append(compare_status(netbox_vm, proxmox_vm))

    if vm_comparison.issue == Issue.NONE and not all(attr.is_match for attr in vm_comparison.attribute_list):
        vm_comparison.issue = Issue.MISMATCH

    return vm_comparison


def compare_name(
        netbox_vm: Optional[VirtualMachine],
        proxmox_vm: Optional[ProxmoxVirtualMachine]
) -> ComparedAttribute:
    netbox_value = None
    proxmox_value = None

    if netbox_vm is not None:
        netbox_value = netbox_vm.name

    if proxmox_vm is not None:
        proxmox_value = proxmox_vm.name

    is_match = netbox_value == proxmox_value

    return ComparedAttribute(
        name="Name",
        netbox_value=netbox_value,
        proxmox_value=proxmox_value,
        is_match=is_match
    )


def compare_node(
        netbox_vm: Optional[VirtualMachine],
        proxmox_vm: Optional[ProxmoxVirtualMachine]
) -> ComparedAttribute:
    netbox_value = None
    proxmox_value = None

    if netbox_vm is not None:
        if netbox_vm.device is not None:
            netbox_value = str(netbox_vm.device.name)

    if proxmox_vm is not None:
        proxmox_value = str(proxmox_vm.node_name)

    is_match = netbox_value == proxmox_value

    return ComparedAttribute(
        name="Node",
        netbox_value=netbox_value,
        proxmox_value=proxmox_value,
        is_match=is_match
    )


def compare_type(
        netbox_vm: Optional[VirtualMachine],
        proxmox_vm: Optional[ProxmoxVirtualMachine]
) -> ComparedAttribute:
    netbox_value = None
    proxmox_value = None

    if netbox_vm is not None:
        netbox_value = str(ProxmoxVirtualMachineReference.from_netbox_vm(netbox_vm).virtualization_type)

    if proxmox_vm is not None:
        proxmox_value = str(proxmox_vm.virtualization_type)

    is_match = netbox_value == proxmox_value

    return ComparedAttribute(
        name="Type",
        netbox_value=netbox_value,
        proxmox_value=proxmox_value,
        is_match=is_match
    )


def compare_status(
        netbox_vm: Optional[VirtualMachine],
        proxmox_vm: Optional[ProxmoxVirtualMachine]
) -> ComparedAttribute:
    netbox_value = None
    proxmox_value = None

    if netbox_vm is not None:
        netbox_value = netbox_vm.status

    if proxmox_vm is not None:
        if proxmox_vm.virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_LXC:
            proxmox_value = proxmox_vm.base_lxc.status
        elif proxmox_vm.virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_QEMU:
            proxmox_value = proxmox_vm.base_qemu.status

    is_match = netbox_value == proxmox_value

    return ComparedAttribute(
        name="Status",
        netbox_value=netbox_value,
        proxmox_value=proxmox_value,
        is_match=is_match
    )
