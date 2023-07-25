from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.proxmox_api.nodes import get_proxmox_virtual_machine
from virtualization.models import VirtualMachine

from netmox.synchronization import ComparedProperty
from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer
from netmox.proxmox_api.virtual_machines import ProxmoxVirtualMachine, update_vm_config


class VirtualMachineNameComparer(VirtualMachinePropertyComparer):
    id = "name"
    name = "Name"

    def compare(
            self,
            conn: ProxmoxConnection,
            node_name: str,
            vmid: int,
            netbox_vm: VirtualMachine,
            proxmox_vm: ProxmoxVirtualMachine
    ) -> ComparedProperty:
        netbox_value = netbox_vm.name if netbox_vm is not None else None
        proxmox_value = proxmox_vm.name if proxmox_vm is not None else None
        is_match = self.is_match(netbox_value, proxmox_value)
        is_editable = netbox_vm is not None and proxmox_vm is not None and not is_match

        return ComparedProperty(
            id=self.id,
            name=self.name,
            netbox_value=netbox_value,
            netbox_is_editable=is_editable,
            proxmox_value=proxmox_value,
            proxmox_is_editable=is_editable,
            is_match=is_match
        )

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        vm = get_proxmox_virtual_machine(conn, node_name, vmid)
        return vm.name

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        return vm.name

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.name = proxmox_value
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        vm_ref = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid)

        update_vm_config(conn, node_name, vmid, vm_ref.virtualization_type, {"hostname": netbox_value})
