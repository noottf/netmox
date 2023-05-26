from typing import List
from enum import Enum
from dataclasses import dataclass

from dcim.models import Device

from netmox.models import ProxmoxConnection
from netmox.proxmox import nodes
from netmox.proxmox.nodes import ProxmoxNode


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
    is_mismatch: bool


@dataclass
class NodeComparison:
    name: str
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

