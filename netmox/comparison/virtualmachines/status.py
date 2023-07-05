from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.proxmox_api.nodes import get_virtual_machine
from virtualization.choices import VirtualMachineStatusChoices
from virtualization.models import VirtualMachine

from netmox.choices import ProxmoxVirtualMachineTypeChoices, ProxmoxVirtualMachineStatusChoices, get_badge_info
from netmox.proxmox_api.virtual_machines import ProxmoxVirtualMachine
from netmox.comparison import ComparedProperty
from netmox.comparison.virtualmachines import VirtualMachinePropertyComparer


class VirtualMachineStatusComparer(VirtualMachinePropertyComparer):
    id = "status"
    name = "Status"

    def compare(self, netbox_vm: VirtualMachine, proxmox_vm: ProxmoxVirtualMachine) -> ComparedProperty:
        netbox_status = None
        proxmox_status = None

        if netbox_vm is not None:
            netbox_status = netbox_vm.status

        if proxmox_vm is not None:
            proxmox_status = proxmox_vm.status

        is_match = True

        if netbox_status is None or proxmox_status is None:
            is_match = False
        elif netbox_status == VirtualMachineStatusChoices.STATUS_ACTIVE:
            is_match = proxmox_status == ProxmoxVirtualMachineStatusChoices.STATUS_RUNNING
        elif netbox_status == VirtualMachineStatusChoices.STATUS_OFFLINE:
            is_match = proxmox_status == ProxmoxVirtualMachineStatusChoices.STATUS_STOPPED

        netbox_value = get_badge_info(VirtualMachineStatusChoices, netbox_status)
        proxmox_value = get_badge_info(ProxmoxVirtualMachineStatusChoices, proxmox_status)

        return ComparedProperty(self.id, self.name, netbox_value, proxmox_value, is_match)

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        vm = get_virtual_machine(conn, node_name, vmid)
        return str(vm.status)

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        vm = ProxmoxVirtualMachineReference.from_node_name_and_vmid(node_name, vmid).netbox_vm
        return vm.status

    def update_netbox_value(self, connection: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        vm = ProxmoxVirtualMachineReference.from_node_name_and_vmid(node_name, vmid).netbox_vm
       
        if proxmox_value == ProxmoxVirtualMachineStatusChoices.STATUS_RUNNING:
            vm.status = VirtualMachineStatusChoices.STATUS_ACTIVE
        elif proxmox_value == ProxmoxVirtualMachineStatusChoices.STATUS_STOPPED:
            vm.status = VirtualMachineStatusChoices.STATUS_OFFLINE
        else:
            raise ValueError(f"The value '{proxmox_value}' is not a valid Proxmox virtual machine status.")
        
        vm.save()

    def update_proxmox_value(self, connection: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        pass
