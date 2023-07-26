from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.proxmox_api.virtual_machines import get_vm_config, update_vm_config

from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer


class VirtualMachineMemoryComparer(VirtualMachinePropertyComparer):
    id = "memory"
    name = "Memory"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        return vm.memory

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        ref = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid)
        if ref is None:
            return None
        else:
            config = get_vm_config(conn, node_name, vmid, ref.virtualization_type)
            return config.get('memory', None)

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.memory = int(float(proxmox_value))
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        virtualization_type = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).virtualization_type
        config = {'memory': netbox_value}
        update_vm_config(conn, node_name, vmid, virtualization_type, config)
