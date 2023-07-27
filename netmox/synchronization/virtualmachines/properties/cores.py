from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.proxmox_api.virtual_machines import get_vm_config, update_vm_config

from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer


class VirtualMachineCoresComparer(VirtualMachinePropertyComparer):
    id = "cores"
    name = "Virtual CPUs"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        return int(vm.vcpus) if vm.vcpus is not None else None

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        ref = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid)
        if ref is None:
            return None
        else:
            config = get_vm_config(conn, node_name, vmid, ref.virtualization_type)
        return config.get('cores', None)

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.vcpus = proxmox_value
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value):
        virtualization_type = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).virtualization_type
        config = {'cores': netbox_value}
        update_vm_config(conn, node_name, vmid, virtualization_type, config)
