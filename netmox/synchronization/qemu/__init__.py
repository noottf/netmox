from typing import List, Optional, Dict

from netmox.choices import ComparisonIssueChoices
from netmox.models import ProxmoxConnection, QemuReference
from netmox.proxmox_api import url_to_proxmox_qemu_ui
from netmox.proxmox_api.nodes import get_proxmox_qemu
from netmox.proxmox_api.virtual_machines import ProxmoxQemu
from netmox.synchronization import ComparedProperty
from netmox.synchronization.qemu.properties import QemuPropertyComparer
from netmox.synchronization.qemu.properties.cores import QemuCoresComparer
from netmox.synchronization.qemu.properties.description import QemuDescriptionComparer
from netmox.synchronization.qemu.properties.memory import QemuMemoryComparer
from netmox.synchronization.qemu.properties.name import QemuNameComparer
from netmox.synchronization.qemu.properties.status import QemuStatusComparer


class QemuComparison:
    vmid: int
    issue: ComparisonIssueChoices
    netbox_instance: Optional[QemuReference]
    proxmox_instance: Optional[ProxmoxQemu]
    netbox_url: Optional[str]
    proxmox_url: Optional[str]
    properties: Dict[str, ComparedProperty]

    def __init__(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        self.vmid = vmid

        self.netbox_instance = QemuReference.find(conn.cluster, node_name, vmid)
        self.proxmox_instance = get_proxmox_qemu(conn, node_name, vmid)
        self.netbox_url = self.netbox_instance.netbox_vm.get_absolute_url() if self.netbox_instance else None
        self.proxmox_url = url_to_proxmox_qemu_ui(conn, vmid) if self.proxmox_instance else None

        self.properties = {comp.id: comp.compare(conn, node_name, vmid, self.netbox_instance, self.proxmox_instance)
                           for comp in qemu_property_comparers}

        all_properties_are_matches = all(value.is_match for key, value in self.properties.items())

        if self.netbox_instance is None:
            self.issue = ComparisonIssueChoices.ISSUE_NETBOX_MISSING
        elif self.proxmox_instance is None:
            self.issue = ComparisonIssueChoices.ISSUE_PROXMOX_MISSING
        elif not all_properties_are_matches:
            self.issue = ComparisonIssueChoices.ISSUE_MISMATCH
        else:
            self.issue = ComparisonIssueChoices.ISSUE_NONE


qemu_property_comparers: List[QemuPropertyComparer] = [
    QemuNameComparer(),
    QemuDescriptionComparer(),
    QemuStatusComparer(),
    QemuCoresComparer(),
    QemuMemoryComparer(),
]


def get_qemu_property_comparer_by_id(comp_id: str) -> QemuPropertyComparer:
    return next((comp for comp in qemu_property_comparers if comp.id == comp_id))
