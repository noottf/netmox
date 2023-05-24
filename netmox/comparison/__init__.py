from typing import List
from enum import Enum
from dataclasses import dataclass

from dcim.models import Device
from virtualization.models import VirtualMachine

from netmox.models import ProxmoxConnection
from netmox.proxmox import nodes
from netmox.proxmox.nodes import ProxmoxNode, ProxmoxVirtualMachine


class Issue(Enum):
    NONE = 0
    MISMATCH = 1
    PROXMOX_MISSING = 2
    NETBOX_MISSING = 3


@dataclass
class ComparedAttribute:
    name: str
    netbox_value: str
    proxmox_value: str
    issue: str


@dataclass
class NodeComparison:
    name: str
    attribute_list: List[ComparedAttribute]
    issue: Issue


@dataclass
class VirtualMachineComparison:
    vmid: int
    attribute_list: List[ComparedAttribute]
    issue: Issue


def compare_node_lists(connection: ProxmoxConnection):
    netbox_node_list: List[Device] = list(Device.objects.filter(cluster=connection.cluster))
    proxmox_node_list: List[ProxmoxNode] = nodes.get_node_list(connection)

    proxmox_names = list(map(lambda proxmox_node: proxmox_node.node, proxmox_node_list))
    netbox_names = list(map(lambda netbox_node: netbox_node.name, netbox_node_list))
    all_names = set(proxmox_names).union(set(netbox_names))

    node_comparison_list: List[NodeComparison] = []

    for name in all_names:
        node_comparison = NodeComparison(name=name, attribute_list=[], issue=Issue.NONE)

        if name not in netbox_names:
            node_comparison.issue = Issue.NETBOX_MISSING
        elif name not in proxmox_names:
            node_comparison.issue = Issue.PROXMOX_MISSING

        node_comparison_list.append(node_comparison)

    node_comparison_list.sort(key=lambda comparison: comparison.name)

    return node_comparison_list


def compare_vms(connection: ProxmoxConnection):
    netbox_vm_list: List[VirtualMachine] = list(VirtualMachine.objects.filter(cluster=connection.cluster))
    proxmox_vm_list: List[ProxmoxVirtualMachine] = nodes.get_vms(connection)

    proxmox_vmids = list(map(lambda proxmox_vm: proxmox_vm.vmid, proxmox_vm_list))
    netbox_vmids = list(map(lambda netbox_vm: netbox_vm.proxmoxvirtualmachinereference.proxmox_vmid, netbox_vm_list))
    all_vmids = set(proxmox_vmids).union(set(netbox_vmids))

    vm_comparison_list: List[VirtualMachineComparison] = []

    for vmid in all_vmids:

        vm_comparison = VirtualMachineComparison(vmid=vmid, attribute_list=[], issue=Issue.NONE)

        if vmid not in netbox_vmids:
            vm_comparison.issue = Issue.NETBOX_MISSING
        elif vmid not in proxmox_vmids:
            vm_comparison.issue = Issue.PROXMOX_MISSING

        vm_comparison_list.append(vm_comparison)

    vm_comparison_list.sort(key=lambda comparison: comparison.vmid)

    return vm_comparison_list
