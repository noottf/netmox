from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.proxmox_api.nodes import get_proxmox_virtual_machine

from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer


class VirtualMachineCpusComparer(VirtualMachinePropertyComparer):
    id = "cpus"
    name = "Virtual CPUs"

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = get_proxmox_virtual_machine(conn, node_name, vmid)
        return vm.cpus

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        return vm.vcpus

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.vcpus = proxmox_value
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value):
        pass
