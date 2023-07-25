from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.proxmox_api.nodes import get_proxmox_virtual_machine

from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer


def bytes_to_megabytes(val):
    return val / 1048576  # 1024 * 1024


class VirtualMachineMemoryComparer(VirtualMachinePropertyComparer):
    id = "memory"
    name = "Memory"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = get_proxmox_virtual_machine(conn, node_name, vmid)
        return bytes_to_megabytes(vm.maxmem)

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        return vm.memory

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.memory = int(float(proxmox_value))
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        pass
