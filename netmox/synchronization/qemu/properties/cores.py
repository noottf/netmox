from netmox.models import ProxmoxConnection, QemuReference
from netmox.proxmox_api.virtual_machines import update_qemu_config, get_qemu_config
from netmox.synchronization.qemu.properties import QemuPropertyComparer


class QemuCoresComparer(QemuPropertyComparer):
    id = "cores"
    name = "Virtual CPUs"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = QemuReference.find(conn.cluster, node_name, vmid).netbox_vm
        return int(vm.vcpus) if vm.vcpus is not None else None

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        config = get_qemu_config(conn, node_name, vmid)
        return config.get('cores', None)

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value):
        vm = QemuReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.vcpus = proxmox_value
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value):
        config = {'cores': netbox_value}
        update_qemu_config(conn, node_name, vmid, config)
