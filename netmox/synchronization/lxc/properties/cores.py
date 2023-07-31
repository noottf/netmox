from netmox.models import ProxmoxConnection, LxcReference
from netmox.proxmox_api.virtual_machines import update_lxc_config, get_lxc_config
from netmox.synchronization.lxc.properties import LxcPropertyComparer


class LxcCoresComparer(LxcPropertyComparer):
    id = "cores"
    name = "Virtual CPUs"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = LxcReference.find(conn.cluster, node_name, vmid).netbox_vm
        return int(vm.vcpus) if vm.vcpus is not None else None

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        config = get_lxc_config(conn, node_name, vmid)
        return config.get('cores', None)

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value):
        vm = LxcReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.vcpus = proxmox_value
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value):
        config = {'cores': netbox_value}
        update_lxc_config(conn, node_name, vmid, config)
