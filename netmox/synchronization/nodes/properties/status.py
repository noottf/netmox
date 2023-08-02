from dcim.models import Device
from dcim.choices import DeviceStatusChoices

from netmox.choices import ProxmoxNodeStatusChoices, get_badge_info
from netmox.models import ProxmoxConnection
from netmox.proxmox_api.nodes import ProxmoxNode, get_proxmox_node
from netmox.synchronization import ComparedProperty
from netmox.synchronization.nodes.properties import NodePropertyComparer


class NodeStatusComparer(NodePropertyComparer):
    id = "status"
    name = "Status"

    def compare(
            self,
            conn: ProxmoxConnection,
            node_name: str,
            netbox_instance: Device,
            proxmox_instance: ProxmoxNode
    ) -> ComparedProperty:
        netbox_value = self.get_netbox_value(conn, node_name) if netbox_instance is not None else None
        proxmox_value = self.get_proxmox_value(conn, node_name) if proxmox_instance is not None else None
        is_editable = netbox_instance is not None and proxmox_instance is not None
        is_match = self.is_match(netbox_value, proxmox_value)

        return ComparedProperty(
            id=self.id,
            name=self.name,
            netbox_value=get_badge_info(DeviceStatusChoices, netbox_value),
            netbox_is_editable=proxmox_value is not None and is_editable and not is_match,
            proxmox_value=get_badge_info(ProxmoxNodeStatusChoices, proxmox_value),
            proxmox_is_editable=False,
            is_match=is_match
        )

    def is_match(self, netbox_value: str, proxmox_value: str) -> bool:
        if netbox_value is None or proxmox_value is None:
            return False
        elif netbox_value == DeviceStatusChoices.STATUS_ACTIVE:
            return proxmox_value == ProxmoxNodeStatusChoices.STATUS_ONLINE
        elif netbox_value == DeviceStatusChoices.STATUS_OFFLINE:
            return proxmox_value == ProxmoxNodeStatusChoices.STATUS_OFFLINE
        else:
            return True

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str) -> str:
        device = Device.objects.filter(cluster=conn.cluster, name=node_name).first()
        return device.status

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str) -> str:
        node = get_proxmox_node(conn, node_name)
        return str(node.status)

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, proxmox_value: str):
        device = Device.objects.filter(cluster=conn.cluster, name=node_name).first()

        if proxmox_value == ProxmoxNodeStatusChoices.STATUS_ONLINE:
            device.status = DeviceStatusChoices.STATUS_ACTIVE
        elif proxmox_value == ProxmoxNodeStatusChoices.STATUS_OFFLINE:
            device.status = DeviceStatusChoices.STATUS_OFFLINE
        elif proxmox_value == ProxmoxNodeStatusChoices.STATUS_UNKNOWN:
            raise ValueError(f"Proxmox node status '{proxmox_value}' has no netbox equivalent.")
        else:
            raise ValueError(f"The value '{proxmox_value}' is not a valid Proxmox node status.")
        pass

        device.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, netbox_value: str):
        pass
