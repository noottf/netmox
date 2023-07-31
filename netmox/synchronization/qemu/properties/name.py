from netmox.models import ProxmoxConnection, QemuReference
from netmox.proxmox_api.nodes import get_proxmox_qemu
from netmox.proxmox_api.virtual_machines import update_qemu_config
from netmox.synchronization.qemu.properties import QemuPropertyComparer


class QemuNameComparer(QemuPropertyComparer):
    id = "name"
    name = "Name"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        vm = QemuReference.find(conn.cluster, node_name, vmid).netbox_vm
        return vm.name

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        vm = get_proxmox_qemu(conn, node_name, vmid)
        return vm.name

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        vm = QemuReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.name = proxmox_value
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        update_qemu_config(conn, node_name, vmid, {"hostname": netbox_value})
