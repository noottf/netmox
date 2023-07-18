from typing import List, Optional, Dict
from dataclasses import dataclass

from dcim.models import Device
from virtualization.models import VirtualMachine

from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.proxmox_api import nodes
from netmox.proxmox_api.nodes import ProxmoxNode, get_vm_list_for_node
from netmox.synchronization import ComparedProperty
from netmox.choices import Issue
from netmox.synchronization.nodes.properties import NodePropertyComparer
from netmox.synchronization.nodes.properties.status import NodeStatusComparer
from netmox.synchronization.virtualmachines import VirtualMachineComparison, compare_vm_lists


@dataclass
class NodeComparison:
    name: str
    issue: Issue
    netbox_node: Optional[Device]
    proxmox_node: Optional[ProxmoxNode]
    properties: Dict[str, ComparedProperty]
    vmids: List[str]

    def __init__(
            self,
            name: str,
            netbox_node: Optional[Device],
            proxmox_node: Optional[ProxmoxNode],
            vmids: List[str]
    ):
        self.name = name
        self.netbox_node = netbox_node
        self.proxmox_node = proxmox_node
        self.properties = {comp.id: comp.compare(netbox_node, proxmox_node) for comp in node_property_comparers}
        self.vmids = vmids

        all_properties_are_matches = all(value.is_match for key, value in self.properties.items())

        if netbox_node is None:
            self.issue = Issue.ISSUE_NETBOX_MISSING
        elif proxmox_node is None:
            self.issue = Issue.ISSUE_PROXMOX_MISSING
        elif not all_properties_are_matches:
            self.issue = Issue.ISSUE_MISMATCH
        else:
            self.issue = Issue.ISSUE_NONE


node_property_comparers: List[NodePropertyComparer] = [
    NodeStatusComparer(),
]


def get_node_property_comparer_by_id(comp_id: str) -> NodePropertyComparer:
    return next((comp for comp in node_property_comparers if comp.id == comp_id))


def compare_node_lists(connection: ProxmoxConnection):
    netbox_node_list: List[Device] = list(Device.objects.filter(cluster=connection.cluster))
    proxmox_node_list: List[ProxmoxNode] = nodes.get_node_list(connection)

    netbox_node_dict = {node.name: node for node in netbox_node_list}
    proxmox_node_dict = {node.node: node for node in proxmox_node_list}

    names = list(set(netbox_node_dict.keys()) | set(proxmox_node_dict.keys()))
    names.sort()

    comparison_list: List[NodeComparison] = []

    for name in names:
        netbox_node = netbox_node_dict.get(name)
        proxmox_node = proxmox_node_dict.get(name)
        vmids = get_vmids_for_node(netbox_node, proxmox_node, connection)
        node_comparison = NodeComparison(name, netbox_node, proxmox_node, vmids)
        comparison_list.append(node_comparison)

    return comparison_list


def get_vmids_for_node(
        netbox_node: Optional[Device],
        proxmox_node: Optional[ProxmoxNode],
        connection: ProxmoxConnection
) -> List[str]:
    netbox_vm_list = []
    if netbox_node is not None:
        netbox_vm_list = list(
            VirtualMachine.objects.filter(device=netbox_node).exclude(proxmoxvirtualmachinereference=None))

    proxmox_vm_list = []
    if proxmox_node is not None:
        proxmox_vm_list = get_vm_list_for_node(connection, proxmox_node.node)

    netbox_vmids = [ProxmoxVirtualMachineReference.from_netbox_vm(vm).proxmox_vmid for vm in netbox_vm_list]
    proxmox_vmids = {vm.vmid: vm for vm in proxmox_vm_list}

    vmids = list(set(netbox_vmids) | set(proxmox_vmids))
    vmids.sort()

    return vmids
