from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.proxmox_api.nodes import get_proxmox_virtual_machine
from virtualization.models import VirtualMachine

from netmox.synchronization import ComparedProperty
from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer
from netmox.proxmox_api.virtual_machines import ProxmoxVirtualMachine


def bytes_to_megabytes(val):
    return val / 1048576  # 1024 * 1024


class VirtualMachineMemoryComparer(VirtualMachinePropertyComparer):
    id = "memory"
    name = "Memory"

    def compare(
            self,
            conn: ProxmoxConnection,
            node_name: str,
            vmid: int,
            netbox_vm: VirtualMachine,
            proxmox_vm: ProxmoxVirtualMachine
    ) -> ComparedProperty:
        netbox_value = netbox_vm.memory if netbox_vm is not None else None
        proxmox_value = bytes_to_megabytes(proxmox_vm.maxmem) if proxmox_vm is not None else None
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
        return str(bytes_to_megabytes(vm.maxmem))

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        return str(vm.memory)

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        vm.memory = int(float(proxmox_value))
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        pass
