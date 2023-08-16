from typing import List, Optional, Dict

from netmox.choices import ComparisonIssueChoices
from netmox.models import ProxmoxConnection, LxcReference
from netmox.proxmox_api import url_to_proxmox_lxc_ui
from netmox.proxmox_api.nodes import get_proxmox_lxc
from netmox.proxmox_api.virtual_machines import ProxmoxLxc
from netmox.synchronization import ComparedProperty
from netmox.synchronization.lxc.properties import LxcPropertyComparer
from netmox.synchronization.lxc.properties.cores import LxcCoresComparer
from netmox.synchronization.lxc.properties.description import LxcDescriptionComparer
from netmox.synchronization.lxc.properties.memory import LxcMemoryComparer
from netmox.synchronization.lxc.properties.name import LxcNameComparer
from netmox.synchronization.lxc.properties.status import LxcStatusComparer
from netmox.synchronization.lxc.properties.swap import LxcSwapComparer


class LxcComparison:
    vmid: int
    issue: ComparisonIssueChoices
    netbox_instance: Optional[LxcReference]
    proxmox_instance: Optional[ProxmoxLxc]
    netbox_url: Optional[str]
    proxmox_url: Optional[str]
    properties: Dict[str, ComparedProperty]

    def __init__(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        self.vmid = vmid

        self.netbox_instance = LxcReference.find(conn.cluster, node_name, vmid)
        self.proxmox_instance = get_proxmox_lxc(conn, node_name, vmid)
        self.netbox_url = self.netbox_instance.netbox_vm.get_absolute_url() if self.netbox_instance else None
        self.proxmox_url = url_to_proxmox_lxc_ui(conn, vmid) if self.proxmox_instance else None

        self.properties = {comp.id: comp.compare(conn, node_name, vmid, self.netbox_instance, self.proxmox_instance)
                           for comp in lxc_property_comparers}

        all_properties_are_matches = all(value.is_match for key, value in self.properties.items())

        if self.netbox_instance is None:
            self.issue = ComparisonIssueChoices.ISSUE_NETBOX_MISSING
        elif self.proxmox_instance is None:
            self.issue = ComparisonIssueChoices.ISSUE_PROXMOX_MISSING
        elif not all_properties_are_matches:
            self.issue = ComparisonIssueChoices.ISSUE_MISMATCH
        else:
            self.issue = ComparisonIssueChoices.ISSUE_NONE


lxc_property_comparers: List[LxcPropertyComparer] = [
    LxcNameComparer(),
    LxcDescriptionComparer(),
    LxcStatusComparer(),
    LxcCoresComparer(),
    LxcMemoryComparer(),
    LxcSwapComparer(),
]


def get_lxc_property_comparer_by_id(comp_id: str) -> LxcPropertyComparer:
    return next((comp for comp in lxc_property_comparers if comp.id == comp_id))
