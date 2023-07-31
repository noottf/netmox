from netmox.models import ProxmoxConnection, LxcReference
from netmox.proxmox_api.nodes import get_proxmox_lxc
from netmox.proxmox_api.virtual_machines import update_lxc_config
from netmox.synchronization.lxc.properties import LxcPropertyComparer


class LxcNameComparer(LxcPropertyComparer):
    id = "name"
    name = "Name"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        vm = LxcReference.find(conn.cluster, node_name, vmid).netbox_vm
        return vm.name

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        vm = get_proxmox_lxc(conn, node_name, vmid)
        return vm.name

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        vm = LxcReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.name = proxmox_value
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        update_lxc_config(conn, node_name, vmid, {"hostname": netbox_value})
