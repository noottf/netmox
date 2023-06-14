from netmox.models import ProxmoxVirtualMachineReference
from virtualization.models import VirtualMachine

from netmox.proxmox.nodes import ProxmoxVirtualMachine
from netmox.comparison import ComparedProperty
from netmox.comparison.virtualmachines import VirtualMachinePropertyComparer


class VirtualMachineTypeComparer(VirtualMachinePropertyComparer):
    id = "type"
    name = "Virtualization Type"

    def compare(self, netbox_vm: VirtualMachine, proxmox_vm: ProxmoxVirtualMachine) -> ComparedProperty:
        netbox_value = None
        proxmox_value = None

        if netbox_vm is not None:
            netbox_value = str(ProxmoxVirtualMachineReference.from_netbox_vm(netbox_vm).virtualization_type)

        if proxmox_vm is not None:
            proxmox_value = str(proxmox_vm.virtualization_type)

        is_match = netbox_value == proxmox_value

        return ComparedProperty(self.name, netbox_value, proxmox_value, is_match)

    def update_netbox(self):
        pass

    def update_proxmox(self):
        pass
