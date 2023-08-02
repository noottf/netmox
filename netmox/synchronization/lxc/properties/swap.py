from netmox.models import ProxmoxConnection, LxcReference
from netmox.proxmox_api.virtual_machines import get_lxc_config, update_lxc_config
from netmox.synchronization.lxc.properties import LxcPropertyComparer


class LxcSwapComparer(LxcPropertyComparer):
    id = "swap"
    name = "Swap"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        ref = LxcReference.find(conn.cluster, node_name, vmid)
        return ref.swap

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        config = get_lxc_config(conn, node_name, vmid)
        return config.get('swap', None)

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        ref = LxcReference.find(conn.cluster, node_name, vmid)
        ref.swap = int(float(proxmox_value))
        ref.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        config = {'swap': netbox_value}
        update_lxc_config(conn, node_name, vmid, config)
