from netmox.models import ProxmoxConnection, QemuReference
from netmox.proxmox_api.virtual_machines import get_qemu_config, update_qemu_config
from netmox.synchronization.qemu.properties import QemuPropertyComparer


class QemuMemoryComparer(QemuPropertyComparer):
    id = "memory"
    name = "Memory"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = QemuReference.find(conn.cluster, node_name, vmid).netbox_vm
        return vm.memory

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        config = get_qemu_config(conn, node_name, vmid)
        return config.get('memory', None)

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        vm = QemuReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.memory = int(float(proxmox_value))
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        config = {'memory': netbox_value}
        update_qemu_config(conn, node_name, vmid, config)
