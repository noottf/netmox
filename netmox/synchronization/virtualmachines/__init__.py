from typing import List, Optional, Dict
from virtualization.models import VirtualMachine

from netmox.choices import Issue
from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.proxmox_api.nodes import get_proxmox_virtual_machine
from netmox.proxmox_api.virtual_machines import ProxmoxVirtualMachine
from netmox.synchronization import ComparedProperty
from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer
from netmox.synchronization.virtualmachines.properties.name import VirtualMachineNameComparer
from netmox.synchronization.virtualmachines.properties.description import VirtualMachineDescriptionComparer
from netmox.synchronization.virtualmachines.properties.status import VirtualMachineStatusComparer
from netmox.synchronization.virtualmachines.properties.type import VirtualMachineTypeComparer
from netmox.synchronization.virtualmachines.properties.cores import VirtualMachineCoresComparer
from netmox.synchronization.virtualmachines.properties.memory import VirtualMachineMemoryComparer


class VirtualMachineComparison:
    vmid: int
    issue: Issue
    netbox_vm: Optional[VirtualMachine]
    proxmox_vm: Optional[ProxmoxVirtualMachine]
    properties: Dict[str, ComparedProperty]

    def __init__(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        self.vmid = vmid

        netbox_vm_ref = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid)
        netbox_vm = netbox_vm_ref.netbox_vm if netbox_vm_ref is not None else None
        proxmox_vm = get_proxmox_virtual_machine(conn, node_name, vmid)

        self.netbox_vm = netbox_vm
        self.proxmox_vm = proxmox_vm
        self.properties = {
            comp.id: comp.compare(conn, node_name, vmid, netbox_vm, proxmox_vm) for comp in vm_property_comparers
        }

        all_properties_are_matches = all(value.is_match for key, value in self.properties.items())

        if netbox_vm is None:
            self.issue = Issue.ISSUE_NETBOX_MISSING
        elif proxmox_vm is None:
            self.issue = Issue.ISSUE_PROXMOX_MISSING
        elif not all_properties_are_matches:
            self.issue = Issue.ISSUE_MISMATCH
        else:
            self.issue = Issue.ISSUE_NONE


vm_property_comparers: List[VirtualMachinePropertyComparer] = [
    VirtualMachineNameComparer(),
    VirtualMachineDescriptionComparer(),
    VirtualMachineTypeComparer(),
    VirtualMachineStatusComparer(),
    VirtualMachineCoresComparer(),
    VirtualMachineMemoryComparer(),
]


def get_vm_property_comparer_by_id(comp_id: str) -> VirtualMachinePropertyComparer:
    return next((comp for comp in vm_property_comparers if comp.id == comp_id))
