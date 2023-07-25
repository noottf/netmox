from netmox.models import ProxmoxConnection, ProxmoxVirtualMachineReference
from netmox.proxmox_api.nodes import get_proxmox_virtual_machine
from virtualization.choices import VirtualMachineStatusChoices
from virtualization.models import VirtualMachine

from netmox.choices import ProxmoxVirtualMachineStatusChoices, get_badge_info, ProxmoxVirtualMachineTypeChoices, \
    ChoiceBadgeInfo
from netmox.proxmox_api.virtual_machines import ProxmoxVirtualMachine, start_lxc, stop_lxc, start_qemu, stop_qemu
from netmox.synchronization import ComparedProperty
from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer


class VirtualMachineStatusComparer(VirtualMachinePropertyComparer):
    id = "status"
    name = "Status"

    def is_match(self, netbox_value: ChoiceBadgeInfo, proxmox_value: ChoiceBadgeInfo):
        if netbox_value is None or proxmox_value is None:
            return False
        elif netbox_value.choice == VirtualMachineStatusChoices.STATUS_ACTIVE:
            return proxmox_value.choice == ProxmoxVirtualMachineStatusChoices.STATUS_RUNNING
        elif netbox_value.choice == VirtualMachineStatusChoices.STATUS_OFFLINE:
            return proxmox_value.choice == ProxmoxVirtualMachineStatusChoices.STATUS_STOPPED
        else:
            return True

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = get_proxmox_virtual_machine(conn, node_name, vmid)
        return get_badge_info(ProxmoxVirtualMachineStatusChoices, vm.status)

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = ProxmoxVirtualMachineReference.find(conn.cluster, node_name, vmid).netbox_vm
        return get_badge_info(VirtualMachineStatusChoices, vm.status)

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
