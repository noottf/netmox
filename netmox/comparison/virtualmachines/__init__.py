from abc import abstractmethod
from typing import List, Optional, Dict
from dataclasses import dataclass

from virtualization.models import VirtualMachine

from netmox.models import ProxmoxVirtualMachineReference
from netmox.proxmox.nodes import ProxmoxVirtualMachine
from netmox.comparison import Issue, ComparedProperty
from netmox.comparison.virtualmachines.name import VirtualMachineNameComparer
from netmox.comparison.virtualmachines.status import VirtualMachineStatusComparer
from netmox.comparison.virtualmachines.type import VirtualMachineTypeComparer


class VirtualMachinePropertyComparer:
    id: str
    name: str

    @abstractmethod
    def compare(self, netbox_vm: VirtualMachine, proxmox_vm: ProxmoxVirtualMachine) -> ComparedProperty:
        pass

    @abstractmethod
    def update_netbox(self):
        pass

    @abstractmethod
    def update_proxmox(self):
        pass


property_comparers: List[VirtualMachinePropertyComparer] = [
    VirtualMachineNameComparer(),
    VirtualMachineTypeComparer(),
    VirtualMachineStatusComparer(),
]


@dataclass
class VirtualMachineComparison:
    vmid: int
    issue: Issue
    properties: Dict[str, ComparedProperty]


def compare_vm_lists(netbox_vm_list: List[VirtualMachine], proxmox_vm_list: List[ProxmoxVirtualMachine]):
    netbox_vm_dict = {ProxmoxVirtualMachineReference.from_netbox_vm(vm).proxmox_vmid: vm for vm in netbox_vm_list}
    proxmox_vm_dict = {vm.vmid: vm for vm in proxmox_vm_list}

    vmids = list(set(netbox_vm_dict.keys()) | set(proxmox_vm_dict.keys()))
    vmids.sort()

    comparison_list: List[VirtualMachineComparison] = []

    for vmid in vmids:
        new_comparison = compare_vms(vmid, netbox_vm_dict.get(vmid), proxmox_vm_dict.get(vmid))
        comparison_list.append(new_comparison)

    return comparison_list


def compare_vms(
        vmid: int,
        netbox_vm: Optional[VirtualMachine],
        proxmox_vm: Optional[ProxmoxVirtualMachine]
) -> VirtualMachineComparison:
    vm_comparison = VirtualMachineComparison(vmid=vmid, issue=Issue.NONE, properties={})

    if netbox_vm is None:
        vm_comparison.issue = Issue.NETBOX_MISSING
    elif proxmox_vm is None:
        vm_comparison.issue = Issue.PROXMOX_MISSING

    vm_comparison.properties = {comparer.id: comparer.compare(netbox_vm, proxmox_vm) for comparer in property_comparers}

    all_properties_are_matches = all(value.is_is_match for key, value in vm_comparison.properties.items())
    if vm_comparison.issue == Issue.NONE and not all_properties_are_matches:
        vm_comparison.issue = Issue.MISMATCH

    return vm_comparison
