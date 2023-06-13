from abc import abstractmethod
from typing import List, Optional, Dict
from dataclasses import dataclass

from dcim.choices import DeviceStatusChoices
from dcim.models import Device
from virtualization.models import VirtualMachine

from netmox.models import ProxmoxConnection
from netmox.proxmox import nodes
from netmox.proxmox.nodes import ProxmoxNode, get_vm_list_for_node
from netmox.choices import ProxmoxNodeStatusChoices
from netmox.comparison import Issue
from netmox.comparison.virtualmachines import VirtualMachineComparison, compare_vm_lists


class NodeAttributeComparison:
    attribute_id: str
    attribute_readable: str
    netbox_node: Optional[Device]
    proxmox_node: Optional[ProxmoxNode]

    @abstractmethod
    def is_matching(self):
        raise NotImplementedError

    @abstractmethod
    def update_netbox(self):
        raise NotImplementedError

    @abstractmethod
    def update_proxmox(self):
        raise NotImplementedError


class NodeStatusComparison(NodeAttributeComparison):
    attribute_id = "status"
    attribute_readable = "Status"

    def __init__(self, netbox_node: Optional[Device], proxmox_node: Optional[ProxmoxNode]):
        self.netbox_node = netbox_node
        self.proxmox_node = proxmox_node
        self.netbox_value = netbox_node.status if self.netbox_node is not None else None
        self.proxmox_value = proxmox_node.status if self.proxmox_node is not None else None

    def is_matching(self):
        if self.netbox_value == DeviceStatusChoices.STATUS_ACTIVE:
            return self.proxmox_value == ProxmoxNodeStatusChoices.STATUS_ONLINE
        elif self.netbox_value == DeviceStatusChoices.STATUS_OFFLINE:
            return self.proxmox_value == ProxmoxNodeStatusChoices.STATUS_OFFLINE
        else:
            return True

    def update_netbox(self):
        raise NotImplementedError  # todo

    def update_proxmox(self):
        raise NotImplementedError  # todo


@dataclass
class NodeComparison:
    name: str
    attributes: Dict[str, NodeAttributeComparison]
    issue: Issue
    vm_comparisons: List[VirtualMachineComparison]

    def add_attribute(self, attribute: NodeAttributeComparison):
        self.attributes[attribute.attribute_id] = attribute
        pass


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
    node_comparison = NodeComparison(name=name, issue=Issue.NONE, vm_comparisons=[], attributes={})

    if netbox_node is None:
        node_comparison.issue = Issue.NETBOX_MISSING
    elif proxmox_node is None:
        node_comparison.issue = Issue.PROXMOX_MISSING

    node_comparison.add_attribute(NodeStatusComparison(netbox_node, proxmox_node))

    all_attributes_are_matching = all(value.is_matching() for key, value in node_comparison.attributes.items())
    if node_comparison.issue == Issue.NONE and not all_attributes_are_matching:
        node_comparison.issue = Issue.MISMATCH

    node_comparison.vm_comparisons = compare_node_vms(netbox_node, proxmox_node, connection)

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
