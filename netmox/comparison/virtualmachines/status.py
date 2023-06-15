from virtualization.choices import VirtualMachineStatusChoices
from virtualization.models import VirtualMachine

from netmox.choices import ProxmoxVirtualMachineTypeChoices, ProxmoxVirtualMachineStatusChoices, get_badge_color, \
    get_badge_display
from netmox.proxmox.nodes import ProxmoxVirtualMachine
from netmox.comparison import ComparedProperty
from netmox.comparison.virtualmachines import VirtualMachinePropertyComparer


class VirtualMachineStatusComparer(VirtualMachinePropertyComparer):
    id = "status"
    name = "Status"

    def compare(self, netbox_vm: VirtualMachine, proxmox_vm: ProxmoxVirtualMachine) -> ComparedProperty:
        netbox_status = None
        proxmox_status = None

        if netbox_vm is not None:
            netbox_status = netbox_vm.status

        if proxmox_vm is not None:
            if proxmox_vm.virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_LXC:
                proxmox_status = proxmox_vm.base_lxc.status
            elif proxmox_vm.virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_QEMU:
                proxmox_status = proxmox_vm.base_qemu.status

        is_match = True
        if netbox_status == VirtualMachineStatusChoices.STATUS_ACTIVE:
            is_match = proxmox_status == ProxmoxVirtualMachineStatusChoices.STATUS_RUNNING
        elif netbox_status == VirtualMachineStatusChoices.STATUS_OFFLINE:
            is_match = proxmox_status == ProxmoxVirtualMachineStatusChoices.STATUS_STOPPED

        netbox_value = {
            "choice": netbox_status,
            "color": get_badge_color(VirtualMachineStatusChoices, netbox_status),
            "display": get_badge_display(VirtualMachineStatusChoices, netbox_status),
        }

        proxmox_value = {
            "choice": proxmox_status,
            "color": get_badge_color(ProxmoxVirtualMachineStatusChoices, proxmox_status),
            "display": get_badge_display(ProxmoxVirtualMachineStatusChoices, proxmox_status),
        }

        return ComparedProperty(self.name, netbox_value, proxmox_value, is_match)

    def update_netbox(self):
        pass

    def update_proxmox(self):
        pass
