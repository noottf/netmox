from typing import List, Optional
from dataclasses import dataclass

from dcim.models import Device

from netmox.models import ProxmoxConnection
from netmox.proxmox import nodes
from netmox.proxmox.nodes import ProxmoxNode
from netmox.comparison import ComparedAttribute, Issue


@dataclass
class NodeComparison:
    name: str
    attribute_list: List[ComparedAttribute]
    issue: Issue


def compare_node_lists(connection: ProxmoxConnection):
    netbox_node_list: List[Device] = list(Device.objects.filter(cluster=connection.cluster))
    proxmox_node_list: List[ProxmoxNode] = nodes.get_node_list(connection)

    netbox_node_dict = {node.name: node for node in netbox_node_list}
    proxmox_node_dict = {node.node: node for node in proxmox_node_list}

    names = list(set(netbox_node_dict.keys()) | set(proxmox_node_dict.keys()))
    names.sort()

    comparison_list: List[NodeComparison] = []

    for name in names:
        new_comparison = compare_nodes(name, netbox_node_dict.get(name), proxmox_node_dict.get(name))
        comparison_list.append(new_comparison)

    return comparison_list


def compare_nodes(
        name: str,
        netbox_node: Optional[Device],
        proxmox_node: Optional[ProxmoxNode]
) -> NodeComparison:
    node_comparison = NodeComparison(name=name, attribute_list=[], issue=Issue.NONE)

    if netbox_node is None:
        node_comparison.issue = Issue.NETBOX_MISSING
    elif proxmox_node is None:
        node_comparison.issue = Issue.PROXMOX_MISSING

    node_comparison.attribute_list.append(compare_status(netbox_node, proxmox_node))

    if node_comparison.issue == Issue.NONE and not all(attr.is_match for attr in node_comparison.attribute_list):
        node_comparison.issue = Issue.MISMATCH

    return node_comparison


def compare_status(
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