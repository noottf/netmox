from typing import List, Optional
from dataclasses import dataclass

from dcim.models import Device
from virtualization.models import VirtualMachine

from netmox.models import ProxmoxConnection
from netmox.proxmox import nodes
from netmox.proxmox.nodes import ProxmoxNode, get_vm_list_for_node
from netmox.comparison import ComparedAttribute, Issue
from netmox.comparison.virtualmachines import VirtualMachineComparison, compare_vm_lists


@dataclass
class NodeComparison:
    name: str
    attribute_list: List[ComparedAttribute]
    issue: Issue
    vm_comparison_list: List[VirtualMachineComparison]


def compare_node_lists(connection: ProxmoxConnection):
    netbox_node_list: List[Device] = list(Device.objects.filter(cluster=connection.cluster))
    proxmox_node_list: List[ProxmoxNode] = nodes.get_node_list(connection)

    netbox_node_dict = {node.name: node for node in netbox_node_list}
    proxmox_node_dict = {node.node: node for node in proxmox_node_list}

    names = list(set(netbox_node_dict.keys()) | set(proxmox_node_dict.keys()))
    names.sort()

    comparison_list: List[NodeComparison] = []

    for name in names:
        new_comparison = compare_nodes(name, netbox_node_dict.get(name), proxmox_node_dict.get(name), connection)
        comparison_list.append(new_comparison)

    return comparison_list


def compare_nodes(
        name: str,
        netbox_node: Optional[Device],
        proxmox_node: Optional[ProxmoxNode],
        connection: ProxmoxConnection
) -> NodeComparison:
    node_comparison = NodeComparison(name=name, attribute_list=[], issue=Issue.NONE, vm_comparison_list=[])

    if netbox_node is None:
        node_comparison.issue = Issue.NETBOX_MISSING
    elif proxmox_node is None:
        node_comparison.issue = Issue.PROXMOX_MISSING

    node_comparison.attribute_list.append(compare_node_status(netbox_node, proxmox_node))

    if node_comparison.issue == Issue.NONE and not all(attr.is_match for attr in node_comparison.attribute_list):
        node_comparison.issue = Issue.MISMATCH

    node_comparison.vm_comparison_list = compare_node_vms(netbox_node, proxmox_node, connection)

    return node_comparison


def compare_node_vms(
        netbox_node: Optional[Device],
        proxmox_node: Optional[ProxmoxNode],
        connection: ProxmoxConnection
) -> List[VirtualMachineComparison]:
    netbox_vm_list = []
    if netbox_node is not None:
        netbox_vm_list = list(VirtualMachine.objects.filter(device=netbox_node))

    proxmox_vm_list = []
    if proxmox_node is not None:
        proxmox_vm_list = get_vm_list_for_node(connection, proxmox_node.node)

    vm_comparison_list = compare_vm_lists(netbox_vm_list, proxmox_vm_list)

    return vm_comparison_list


def compare_node_status(
        netbox_node: Optional[Device],
        proxmox_node: Optional[ProxmoxNode]
) -> ComparedAttribute:
    netbox_value = None
    proxmox_value = None

    if netbox_node is not None:
        netbox_value = netbox_node.status

    if proxmox_node is not None:
        proxmox_value = proxmox_node.status

    is_match = netbox_value == proxmox_value

    return ComparedAttribute(
        name="Status",
        netbox_value=netbox_value,
        proxmox_value=proxmox_value,
        is_match=is_match
    )
