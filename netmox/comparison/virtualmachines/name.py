from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from virtualization.models import VirtualMachine

from netmox.comparison import ComparedProperty
from netmox.comparison.virtualmachines import VirtualMachinePropertyComparer
from netmox.proxmox_api.virtual_machines import ProxmoxVirtualMachine


class VirtualMachineNameComparer(VirtualMachinePropertyComparer):
    id = "name"
    name = "Name"

    def compare(self, netbox_vm: VirtualMachine, proxmox_vm: ProxmoxVirtualMachine) -> ComparedProperty:
        netbox_value = netbox_vm.name if netbox_vm is not None else None
        proxmox_value = proxmox_vm.name if proxmox_vm is not None else None
        is_match = netbox_value == proxmox_value

        return ComparedProperty(self.id, self.name, netbox_value, proxmox_value, is_match)

    def update_netbox(self, connection: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        vm = ProxmoxVirtualMachineReference.from_node_name_and_vmid(node_name, vmid).netbox_vm
        vm.name = proxmox_value
        vm.save()

    def update_proxmox(self, connection: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        pass
