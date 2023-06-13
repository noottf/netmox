from abc import abstractmethod
from typing import List, Optional, Dict
from dataclasses import dataclass

from virtualization.choices import VirtualMachineStatusChoices
from virtualization.models import VirtualMachine

from netmox.comparison import Issue
from netmox.models import ProxmoxVirtualMachineReference
from netmox.choices import ProxmoxVirtualMachineTypeChoices, ProxmoxVirtualMachineStatusChoices
from netmox.proxmox.nodes import ProxmoxVirtualMachine


class VirtualMachineAttributeComparison:
    attribute_id: str
    attribute_readable: str
    netbox_vm: Optional[VirtualMachine]
    proxmox_vm: Optional[ProxmoxVirtualMachine]

    @abstractmethod
    def is_matching(self):
        raise NotImplementedError

    @abstractmethod
    def update_netbox(self):
        raise NotImplementedError

    @abstractmethod
    def update_proxmox(self):
        raise NotImplementedError


class VirtualMachineNameComparison(VirtualMachineAttributeComparison):
    attribute_id = "name"
    attribute_readable = "Name"

    def __init__(self, netbox_vm: Optional[VirtualMachine], proxmox_vm: Optional[ProxmoxVirtualMachine]):
        self.netbox_vm = netbox_vm
        self.proxmox_vm = proxmox_vm
        self.netbox_value = netbox_vm.name if self.netbox_vm is not None else None
        self.proxmox_value = proxmox_vm.name if self.proxmox_vm is not None else None

    def is_matching(self):
        return self.netbox_value == self.proxmox_value

    def update_netbox(self):
        raise NotImplementedError  # todo

    def update_proxmox(self):
        raise NotImplementedError  # todo


class VirtualMachineStatusComparison(VirtualMachineAttributeComparison):
    attribute_id = "status"
    attribute_readable = "Status"

    def __init__(self, netbox_vm: Optional[VirtualMachine], proxmox_vm: Optional[ProxmoxVirtualMachine]):
        self.netbox_vm = netbox_vm
        self.proxmox_vm = proxmox_vm
        self.netbox_value = None
        self.proxmox_value = None

        if netbox_vm is not None:
            self.netbox_value = netbox_vm.status

        if proxmox_vm is not None:
            if proxmox_vm.virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_LXC:
                self.proxmox_value = proxmox_vm.base_lxc.status
            elif proxmox_vm.virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_QEMU:
                self.proxmox_value = proxmox_vm.base_qemu.status

    def is_matching(self):
        if self.netbox_value == VirtualMachineStatusChoices.STATUS_ACTIVE:
            return self.proxmox_value == ProxmoxVirtualMachineStatusChoices.STATUS_RUNNING
        elif self.netbox_value == VirtualMachineStatusChoices.STATUS_OFFLINE:
            return self.proxmox_value == ProxmoxVirtualMachineStatusChoices.STATUS_STOPPED
        else:
            return True

    def update_netbox(self):
        raise NotImplementedError

    def update_proxmox(self):
        raise NotImplementedError


class VirtualMachineTypeComparison(VirtualMachineAttributeComparison):
    attribute_id = "type"
    attribute_readable = "Virtualization Type"

    def __init__(self, netbox_vm: Optional[VirtualMachine], proxmox_vm: Optional[ProxmoxVirtualMachine]):
        self.netbox_vm = netbox_vm
        self.proxmox_vm = proxmox_vm
        self.netbox_value = None
        self.proxmox_value = None

        if netbox_vm is not None:
            self.netbox_value = str(ProxmoxVirtualMachineReference.from_netbox_vm(netbox_vm).virtualization_type)

        if proxmox_vm is not None:
            self.proxmox_value = str(proxmox_vm.virtualization_type)

    def is_matching(self):
        return self.netbox_value == self.proxmox_value

    def update_netbox(self):
        raise NotImplementedError

    def update_proxmox(self):
        raise NotImplementedError


@dataclass
class VirtualMachineComparison:
    vmid: int
    issue: Issue
    attributes: Dict[str, VirtualMachineAttributeComparison]

    def add_attribute(self, attribute: VirtualMachineAttributeComparison):
        self.attributes[attribute.attribute_id] = attribute
        pass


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
    vm_comparison = VirtualMachineComparison(vmid=vmid, issue=Issue.NONE, attributes={})

    if netbox_vm is None:
        vm_comparison.issue = Issue.NETBOX_MISSING
    elif proxmox_vm is None:
        vm_comparison.issue = Issue.PROXMOX_MISSING

    vm_comparison.add_attribute(VirtualMachineNameComparison(netbox_vm, proxmox_vm))
    vm_comparison.add_attribute(VirtualMachineTypeComparison(netbox_vm, proxmox_vm))
    vm_comparison.add_attribute(VirtualMachineStatusComparison(netbox_vm, proxmox_vm))

    all_attributes_are_matching = all(value.is_matching() for key, value in vm_comparison.attributes.items())
    if vm_comparison.issue == Issue.NONE and not all_attributes_are_matching:
        vm_comparison.issue = Issue.MISMATCH

    return vm_comparison
