from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference

from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer
from netmox.proxmox_api.virtual_machines import update_vm_config, get_vm_config


class VirtualMachineDescriptionComparer(VirtualMachinePropertyComparer):
    id = "description"
    name = "Description"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        if vm.description is None:
            return ""
        else:
            return vm.description

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        ref = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid)
        if ref is None:
            return ""
        else:
            config = get_vm_config(conn, node_name, vmid, ref.virtualization_type)
            return config.get('description', "")

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.description = proxmox_value
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value):
        virtualization_type = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).virtualization_type
        config = {'description': netbox_value}
        update_vm_config(conn, node_name, vmid, virtualization_type, config)
