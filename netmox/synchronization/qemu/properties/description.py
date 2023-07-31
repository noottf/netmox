from netmox.models import ProxmoxConnection, QemuReference
from netmox.proxmox_api.virtual_machines import update_qemu_config, get_qemu_config
from netmox.synchronization.qemu.properties import QemuPropertyComparer


class QemuDescriptionComparer(QemuPropertyComparer):
    id = "description"
    name = "Description"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = QemuReference.find(conn.cluster, node_name, vmid).netbox_vm
        if vm.description is None:
            return ""
        else:
            return vm.description

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        config = get_qemu_config(conn, node_name, vmid)
        return config.get('description', "")

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value):
        vm = QemuReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.description = proxmox_value
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value):
        config = {'description': netbox_value}
        update_qemu_config(conn, node_name, vmid, config)
