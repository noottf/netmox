from typing import List, Optional, Dict

from dcim.models import Device
from netmox.choices import ComparisonIssueChoices
from netmox.models import ProxmoxConnection, LxcReference, QemuReference
from netmox.proxmox_api import nodes, url_to_proxmox_node_ui
from netmox.proxmox_api.nodes import ProxmoxNode, get_lxc_list_for_node, get_qemu_list_for_node
from netmox.synchronization import ComparedProperty
from netmox.synchronization.nodes.properties import NodePropertyComparer
from netmox.synchronization.nodes.properties.description import NodeDescriptionComparer
from netmox.synchronization.nodes.properties.status import NodeStatusComparer


class NodeComparison:
    name: str
    issue: ComparisonIssueChoices
    netbox_instance: Optional[Device]
    proxmox_instance: Optional[ProxmoxNode]
    netbox_url: Optional[str]
    proxmox_url: Optional[str]
    properties: Dict[str, ComparedProperty]
    lxc_vmids: List[str]
    qemu_vmids: List[str]

    def __init__(
            self,
            conn: ProxmoxConnection,
            netbox_instance: Optional[Device],
            proxmox_instance: Optional[ProxmoxNode],
            node_name: str,
            lxc_vmids: List[str],
            qemu_vmids: List[str],
    ):
        self.name = node_name
        self.netbox_instance = netbox_instance
        self.proxmox_instance = proxmox_instance
        self.netbox_url = self.netbox_instance.get_absolute_url() if self.netbox_instance else None
        self.proxmox_url = url_to_proxmox_node_ui(conn, node_name)
        self.properties = {comp.id: comp.compare(conn, node_name, netbox_instance, proxmox_instance)
                           for comp in node_property_comparers}
        self.lxc_vmids = lxc_vmids
        self.qemu_vmids = qemu_vmids

        all_properties_are_matches = all(value.is_match for key, value in self.properties.items())

        if netbox_instance is None:
            self.issue = ComparisonIssueChoices.ISSUE_NETBOX_MISSING
        elif proxmox_instance is None:
            self.issue = ComparisonIssueChoices.ISSUE_PROXMOX_MISSING
        elif not all_properties_are_matches:
            self.issue = ComparisonIssueChoices.ISSUE_MISMATCH
        else:
            self.issue = ComparisonIssueChoices.ISSUE_NONE


node_property_comparers: List[NodePropertyComparer] = [
    NodeStatusComparer(),
    NodeDescriptionComparer(),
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
        lxc_vmids = get_lxc_vmids_for_node(netbox_node, proxmox_node, connection)
        qemu_vmids = get_qemu_vmids_for_node(netbox_node, proxmox_node, connection)
        node_comparison = NodeComparison(connection, netbox_node, proxmox_node, name, lxc_vmids, qemu_vmids)
        comparison_list.append(node_comparison)

    return comparison_list


def get_lxc_vmids_for_node(
        netbox_node: Optional[Device],
        proxmox_node: Optional[ProxmoxNode],
        connection: ProxmoxConnection
) -> List[str]:
    netbox_instance_list = []
    if netbox_node is not None:
        netbox_instance_list = list(LxcReference.objects.filter(netbox_vm__device=netbox_node))

    proxmox_instance_list = []
    if proxmox_node is not None:
        proxmox_instance_list = get_lxc_list_for_node(connection, proxmox_node.node)

    netbox_vmids = [lxc_reference.proxmox_vmid for lxc_reference in netbox_instance_list]
    proxmox_vmids = [proxmox_lxc.vmid for proxmox_lxc in proxmox_instance_list]

    vmids = list(set(netbox_vmids) | set(proxmox_vmids))
    vmids.sort()

    return vmids


def get_qemu_vmids_for_node(
        netbox_node: Optional[Device],
        proxmox_node: Optional[ProxmoxNode],
        connection: ProxmoxConnection
) -> List[str]:
    netbox_instance_list = []
    if netbox_node is not None:
        netbox_instance_list = list(QemuReference.objects.filter(netbox_vm__device=netbox_node))

    proxmox_instance_list = []
    if proxmox_node is not None:
        proxmox_instance_list = get_qemu_list_for_node(connection, proxmox_node.node)

    netbox_vmids = [qemu_reference.proxmox_vmid for qemu_reference in netbox_instance_list]
    proxmox_vmids = [proxmox_qemu.vmid for proxmox_qemu in proxmox_instance_list]

    vmids = list(set(netbox_vmids) | set(proxmox_vmids))
    vmids.sort()

    return vmids
