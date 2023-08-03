from dcim.models import Device
from netmox.models import ProxmoxConnection
from netmox.proxmox_api.nodes import get_node_config, update_node_config
from netmox.synchronization.nodes import NodePropertyComparer


class NodeDescriptionComparer(NodePropertyComparer):
    id = "description"
    name = "Description"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str) -> str:
        device = Device.objects.filter(cluster=conn.cluster, name=node_name).first()
        return device.description

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str) -> str:
        config = get_node_config(conn, node_name)
        return config.get('description', "")

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, proxmox_value: str):
        device = Device.objects.filter(cluster=conn.cluster, name=node_name).first()
        device.description = proxmox_value
        device.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, netbox_value: str):
        config = {'description': netbox_value}
        update_node_config(conn, node_name, config)
