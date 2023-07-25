from netmox.choices import get_badge_info, ProxmoxVirtualMachineTypeChoices
from netmox.models import ProxmoxVirtualMachineReference, ProxmoxConnection
from netmox.proxmox_api.nodes import get_proxmox_virtual_machine
from virtualization.models import VirtualMachine

from netmox.proxmox_api.virtual_machines import ProxmoxVirtualMachine
from netmox.synchronization import ComparedProperty
from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer


class VirtualMachineTypeComparer(VirtualMachinePropertyComparer):
    id = "type"
    name = "Virtualization Type"

    def compare(
            self,
            conn: ProxmoxConnection,
            node_name: str,
            vmid: int,
            netbox_vm: VirtualMachine,
            proxmox_vm: ProxmoxVirtualMachine
    ) -> ComparedProperty:
        netbox_type = None
        proxmox_type = None

        if netbox_vm is not None:
            netbox_type = str(ProxmoxVirtualMachineReference.from_netbox_vm(netbox_vm).virtualization_type)

        if proxmox_vm is not None:
            proxmox_type = str(proxmox_vm.virtualization_type)

        is_match = self.is_match(netbox_type, proxmox_type)
        netbox_value = get_badge_info(ProxmoxVirtualMachineTypeChoices, netbox_type)
        proxmox_value = get_badge_info(ProxmoxVirtualMachineTypeChoices, proxmox_type)
        is_editable = netbox_vm is not None and proxmox_vm is not None and not is_match

        return ComparedProperty(
            id=self.id,
            name=self.name,
            netbox_value=netbox_value,
            netbox_is_editable=is_editable,
            proxmox_value=proxmox_value,
            proxmox_is_editable=False,
            is_match=is_match
        )

    def is_match(self, netbox_value: str, proxmox_value: str):
        return netbox_value == proxmox_value

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        vm = get_proxmox_virtual_machine(conn, node_name, vmid)
        return str(vm.virtualization_type)

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        ref = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid)
        return str(ref.virtualization_type)

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        vm_reference = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid)
        vm_reference.virtualization_type = proxmox_value
        vm_reference.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        pass
