from abc import abstractmethod

from dcim.models import Device

from netmox.comparison import ComparedProperty
from netmox.proxmox_api.nodes import ProxmoxNode


class NodePropertyComparer:
    id: str
    name: str

    @abstractmethod
    def compare(self, netbox_node: Device, proxmox_node: ProxmoxNode) -> ComparedProperty:
        pass

    @abstractmethod
    def update_netbox(self):
        pass

    @abstractmethod
    def update_proxmox(self):
        pass
