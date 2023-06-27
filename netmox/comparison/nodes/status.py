from dcim.models import Device
from dcim.choices import DeviceStatusChoices

from netmox.choices import ProxmoxNodeStatusChoices, get_badge_info
from netmox.proxmox_api.nodes import ProxmoxNode
from netmox.comparison import ComparedProperty
from netmox.comparison.nodes.comparer import NodePropertyComparer


class NodeStatusComparer(NodePropertyComparer):
    id = "status"
    name = "Status"

    def compare(self, netbox_node: Device, proxmox_node: ProxmoxNode) -> ComparedProperty:
        netbox_status = netbox_node.status if netbox_node is not None else None
        proxmox_status = proxmox_node.status if proxmox_node is not None else None

        is_match = True

        if netbox_status is None or proxmox_status is None:
            is_match = False
        elif netbox_status == DeviceStatusChoices.STATUS_ACTIVE:
            is_match = proxmox_status == ProxmoxNodeStatusChoices.STATUS_ONLINE
        elif netbox_status == DeviceStatusChoices.STATUS_OFFLINE:
            is_match = proxmox_status == ProxmoxNodeStatusChoices.STATUS_OFFLINE

        netbox_value = get_badge_info(DeviceStatusChoices, netbox_status)
        proxmox_value = get_badge_info(ProxmoxNodeStatusChoices, proxmox_status)

        return ComparedProperty(self.id, self.name, netbox_value, proxmox_value, is_match)

    def update_netbox(self):
        pass

    def update_proxmox(self):
        pass
