from typing import Optional

from netmox.choices import get_badge_info, ProxmoxVirtualMachineTypeChoices, ChoiceBadgeInfo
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
        netbox_value = self.get_netbox_value(conn, node_name, vmid) if netbox_vm is not None else None
        proxmox_value = self.get_proxmox_value(conn, node_name, vmid) if proxmox_vm is not None else None
        is_match = self.is_match(netbox_value, proxmox_value)
        is_editable = netbox_vm is not None and proxmox_vm is not None

        return ComparedProperty(
            id=self.id,
            name=self.name,
            netbox_value=netbox_value,
            netbox_is_editable=proxmox_value is not None and is_editable and not is_match,
            proxmox_value=proxmox_value,
            proxmox_is_editable=False,
            is_match=is_match
        )

    def is_match(self, netbox_value: ChoiceBadgeInfo, proxmox_value: ChoiceBadgeInfo):
        if netbox_value is None or proxmox_value is None:
            return False
        else:
            return netbox_value.choice == proxmox_value.choice

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> Optional[ChoiceBadgeInfo]:
        vm = get_proxmox_virtual_machine(conn, node_name, vmid)
        return get_badge_info(ProxmoxVirtualMachineTypeChoices, vm.virtualization_type)

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> Optional[ChoiceBadgeInfo]:
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid)
        return get_badge_info(ProxmoxVirtualMachineTypeChoices, vm.virtualization_type)

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: ChoiceBadgeInfo):
        vm_reference = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid)
        vm_reference.virtualization_type = proxmox_value.choice
        vm_reference.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value: ChoiceBadgeInfo):
        pass
