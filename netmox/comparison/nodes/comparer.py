from abc import abstractmethod

from dcim.models import Device

from netmox.comparison import ComparedProperty
from netmox.models import ProxmoxConnection
from netmox.proxmox_api.nodes import ProxmoxNode


class NodePropertyComparer:
    id: str
    name: str

    @abstractmethod
    def compare(self, netbox_node: Device, proxmox_node: ProxmoxNode) -> ComparedProperty:
        pass

    @abstractmethod
    def update_netbox(self, connection: ProxmoxConnection, node_name: str, proxmox_value: str):
        pass

    @abstractmethod
    def update_proxmox(self, connection: ProxmoxConnection, node_name: str, netbox_value: str):
        pass
