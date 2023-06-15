from dcim.models import Device
from dcim.choices import DeviceStatusChoices

from netmox.choices import ProxmoxNodeStatusChoices
from netmox.proxmox.nodes import ProxmoxNode
from netmox.comparison import ComparedProperty
from netmox.comparison.nodes.comparer import NodePropertyComparer


class NodeStatusComparer(NodePropertyComparer):
    id = "status"
    name = "Status"

    def compare(self, netbox_node: Device, proxmox_node: ProxmoxNode) -> ComparedProperty:
        netbox_value = netbox_node.status if netbox_node is not None else None
        proxmox_value = proxmox_node.status if proxmox_node is not None else None

        is_match = True
        if netbox_value == DeviceStatusChoices.STATUS_ACTIVE:
            is_match = proxmox_value == ProxmoxNodeStatusChoices.STATUS_ONLINE
        elif netbox_value == DeviceStatusChoices.STATUS_OFFLINE:
            is_match = proxmox_value == ProxmoxNodeStatusChoices.STATUS_OFFLINE

        return ComparedProperty(self.name, netbox_value, proxmox_value, is_match)

    def update_netbox(self):
        pass

    def update_proxmox(self):
        pass
