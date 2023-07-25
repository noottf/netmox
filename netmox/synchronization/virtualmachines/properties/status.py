from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.proxmox_api.nodes import get_proxmox_virtual_machine
from virtualization.choices import VirtualMachineStatusChoices
from virtualization.models import VirtualMachine

from netmox.choices import ProxmoxVirtualMachineStatusChoices, get_badge_info, ProxmoxVirtualMachineTypeChoices
from netmox.proxmox_api.virtual_machines import ProxmoxVirtualMachine, start_lxc, stop_lxc, start_qemu, stop_qemu
from netmox.synchronization import ComparedProperty
from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer


class VirtualMachineStatusComparer(VirtualMachinePropertyComparer):
    id = "status"
    name = "Status"

    def compare(
            self,
            conn: ProxmoxConnection,
            node_name: str,
            vmid: int,
            netbox_vm: VirtualMachine,
            proxmox_vm: ProxmoxVirtualMachine
    ) -> ComparedProperty:
        netbox_status = None
        proxmox_status = None

        if netbox_vm is not None:
            netbox_status = netbox_vm.status

        if proxmox_vm is not None:
            proxmox_status = proxmox_vm.status

        is_match = self.is_match(netbox_status, proxmox_status)

        netbox_value = get_badge_info(VirtualMachineStatusChoices, netbox_status)
        proxmox_value = get_badge_info(ProxmoxVirtualMachineStatusChoices, proxmox_status)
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

    def is_match(self, netbox_value, proxmox_value):
        if netbox_value is None or proxmox_value is None:
            return False
        elif netbox_value == VirtualMachineStatusChoices.STATUS_ACTIVE:
            return proxmox_value == ProxmoxVirtualMachineStatusChoices.STATUS_RUNNING
        elif netbox_value == VirtualMachineStatusChoices.STATUS_OFFLINE:
            return proxmox_value == ProxmoxVirtualMachineStatusChoices.STATUS_STOPPED
        else:
            return True

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        vm = get_proxmox_virtual_machine(conn, node_name, vmid)
        return str(vm.status)

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int) -> str:
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        return str(vm.status)

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value: str):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
       
        if proxmox_value == ProxmoxVirtualMachineStatusChoices.STATUS_RUNNING:
            vm.status = VirtualMachineStatusChoices.STATUS_ACTIVE
        elif proxmox_value == ProxmoxVirtualMachineStatusChoices.STATUS_STOPPED:
            vm.status = VirtualMachineStatusChoices.STATUS_OFFLINE
        else:
            raise ValueError(f"The value '{proxmox_value}' is not a valid Proxmox virtual machine status.")
        
        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value: str):
        proxmox_vm = get_proxmox_virtual_machine(conn, node_name, vmid)

        if proxmox_vm.virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_LXC:
            if netbox_value == VirtualMachineStatusChoices.STATUS_ACTIVE:
                start_lxc(conn, node_name, vmid)
            elif netbox_value == VirtualMachineStatusChoices.STATUS_OFFLINE:
                stop_lxc(conn, node_name, vmid)
            else:
                raise ValueError(f"Cannot update LXC status to '{netbox_value}'.")
        elif proxmox_vm.virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_QEMU:
            if netbox_value == VirtualMachineStatusChoices.STATUS_ACTIVE:
                start_qemu(conn, node_name, vmid)
            elif netbox_value == VirtualMachineStatusChoices.STATUS_OFFLINE:
                stop_qemu(conn, node_name, vmid)
            else:
                raise ValueError(f"Cannot update QEMU status to '{netbox_value}'.")
        else:
            raise ValueError(f"The value '{proxmox_vm.virtualization_type}' is not a known virtual machine type.")
