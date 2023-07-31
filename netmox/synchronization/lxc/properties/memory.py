from netmox.models import ProxmoxConnection, LxcReference
from netmox.proxmox_api.virtual_machines import get_lxc_config, update_lxc_config
from netmox.synchronization.lxc.properties import LxcPropertyComparer


class LxcMemoryComparer(LxcPropertyComparer):
    id = "memory"
    name = "Memory"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = LxcReference.find(conn.cluster, node_name, vmid).netbox_vm
        return vm.memory

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        config = get_lxc_config(conn, node_name, vmid)
        return config.get('memory', None)

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        vm = LxcReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.memory = int(float(proxmox_value))
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        config = {'memory': netbox_value}
        update_lxc_config(conn, node_name, vmid, config)
