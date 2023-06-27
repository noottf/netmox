from abc import abstractmethod

from virtualization.models import VirtualMachine

from netmox.comparison import ComparedProperty
from netmox.models import ProxmoxConnection
from netmox.proxmox_api.virtual_machines import ProxmoxVirtualMachine


class VirtualMachinePropertyComparer:
    id: str
    name: str

    @abstractmethod
    def compare(self, netbox_vm: VirtualMachine, proxmox_vm: ProxmoxVirtualMachine) -> ComparedProperty:
        pass

    @abstractmethod
    def update_netbox(self, conn: ProxmoxConnection, vmid: int, proxmox_value: str):
        pass
        
    @abstractmethod
    def update_proxmox(self, conn: ProxmoxConnection, vmid: int, netbox_value: str):
        pass
