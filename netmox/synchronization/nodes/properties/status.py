from dcim.models import Device
from dcim.choices import DeviceStatusChoices

from netmox.choices import ProxmoxNodeStatusChoices, get_badge_info
from netmox.models import ProxmoxConnection
from netmox.proxmox_api.nodes import ProxmoxNode
from netmox.synchronization import ComparedProperty
from netmox.synchronization.nodes.properties import NodePropertyComparer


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
        is_editable = netbox_node is not None and proxmox_node is not None and not is_match

        return ComparedProperty(
            id=self.id,
            name=self.name,
            netbox_value=netbox_value,
            netbox_is_editable=is_editable,
            proxmox_value=proxmox_value,
            proxmox_is_editable=is_editable,
            is_match=is_match
        )

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str) -> str:
        pass

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str) -> str:
        pass

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, proxmox_value: str):
        node = Device.objects.get(pk=node_name)

        if proxmox_value == ProxmoxNodeStatusChoices.STATUS_ONLINE:
            node.status = DeviceStatusChoices.STATUS_ACTIVE
        elif proxmox_value == ProxmoxNodeStatusChoices.STATUS_OFFLINE:
            node.status = DeviceStatusChoices.STATUS_OFFLINE
        elif proxmox_value == ProxmoxNodeStatusChoices.STATUS_UNKNOWN:
            raise ValueError(f"Proxmox node status '{proxmox_value}' has no netbox equivalent.")
        else:
            raise ValueError(f"The value '{proxmox_value}' is not a valid Proxmox node status.")
        pass

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, netbox_value: str):
        pass

