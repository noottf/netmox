from virtualization.choices import VirtualMachineStatusChoices
from virtualization.models import VirtualMachine

from netmox.choices import ProxmoxVirtualMachineTypeChoices, ProxmoxVirtualMachineStatusChoices
from netmox.proxmox.nodes import ProxmoxVirtualMachine
from netmox.comparison import ComparedProperty
from netmox.comparison.virtualmachines import VirtualMachinePropertyComparer


class VirtualMachineStatusComparer(VirtualMachinePropertyComparer):
    id = "status"
    name = "Status"

    def compare(self, netbox_vm: VirtualMachine, proxmox_vm: ProxmoxVirtualMachine) -> ComparedProperty:
        netbox_value = None
        proxmox_value = None

        if netbox_vm is not None:
            netbox_value = netbox_vm.status

        if proxmox_vm is not None:
            if proxmox_vm.virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_LXC:
                proxmox_value = proxmox_vm.base_lxc.status
            elif proxmox_vm.virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_QEMU:
                proxmox_value = proxmox_vm.base_qemu.status

        is_match = True
        if netbox_value == VirtualMachineStatusChoices.STATUS_ACTIVE:
            is_match = proxmox_value == ProxmoxVirtualMachineStatusChoices.STATUS_RUNNING
        elif netbox_value == VirtualMachineStatusChoices.STATUS_OFFLINE:
            is_match = proxmox_value == ProxmoxVirtualMachineStatusChoices.STATUS_STOPPED

        return ComparedProperty(self.name, netbox_value, proxmox_value, is_match)

    def update_netbox(self):
        pass

    def update_proxmox(self):
        pass
