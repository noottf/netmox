from abc import abstractmethod

from netmox.comparison import ComparedProperty
from netmox.proxmox_api.virtual_machines import ProxmoxVirtualMachine
from virtualization.models import VirtualMachine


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
