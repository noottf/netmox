from typing import List, Optional, Dict

from netmox.synchronization.virtualmachines.properties.cpu import VirtualMachineCpusComparer
from netmox.synchronization.virtualmachines.properties.memory import VirtualMachineMemoryComparer
from virtualization.models import VirtualMachine

from netmox.models import ProxmoxVirtualMachineReference
from netmox.proxmox_api.virtual_machines import ProxmoxVirtualMachine
from netmox.choices import Issue
from netmox.synchronization import ComparedProperty
from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer
from netmox.synchronization.virtualmachines.properties.name import VirtualMachineNameComparer
from netmox.synchronization.virtualmachines.properties.status import VirtualMachineStatusComparer
from netmox.synchronization.virtualmachines.properties.type import VirtualMachineTypeComparer


class VirtualMachineComparison:
    vmid: int
    issue: Issue
    netbox_vm: Optional[VirtualMachine]
    proxmox_vm: Optional[ProxmoxVirtualMachine]
    properties: Dict[str, ComparedProperty]

    def __init__(self, vmid: int, netbox_vm: Optional[VirtualMachine], proxmox_vm: Optional[ProxmoxVirtualMachine]):
        self.vmid = vmid
        self.netbox_vm = netbox_vm
        self.proxmox_vm = proxmox_vm
        self.properties = {comp.id: comp.compare(netbox_vm, proxmox_vm) for comp in vm_property_comparers}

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
    VirtualMachineTypeComparer(),
    VirtualMachineStatusComparer(),
    VirtualMachineCpusComparer(),
    VirtualMachineMemoryComparer(),
]


def get_vm_property_comparer_by_id(comp_id: str) -> VirtualMachinePropertyComparer:
    return next((comp for comp in vm_property_comparers if comp.id == comp_id))


# todo remove
def compare_vm_lists(netbox_vm_list: List[VirtualMachine], proxmox_vm_list: List[ProxmoxVirtualMachine]):
    netbox_vm_dict = {ProxmoxVirtualMachineReference.from_netbox_vm(vm).proxmox_vmid: vm for vm in netbox_vm_list}
    proxmox_vm_dict = {vm.vmid: vm for vm in proxmox_vm_list}

    vmids = list(set(netbox_vm_dict.keys()) | set(proxmox_vm_dict.keys()))
    vmids.sort()

    comparison_list: List[VirtualMachineComparison] = []

    for vmid in vmids:
        new_comparison = VirtualMachineComparison(vmid, netbox_vm_dict.get(vmid), proxmox_vm_dict.get(vmid))
        comparison_list.append(new_comparison)

    return comparison_list
