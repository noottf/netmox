from netmox.choices import ProxmoxVirtualMachineStatusChoices, get_badge_info
from netmox.models import ProxmoxConnection, QemuReference
from netmox.proxmox_api.nodes import get_proxmox_virtual_machine
from netmox.proxmox_api.virtual_machines import start_qemu, stop_qemu, ProxmoxQemu
from netmox.synchronization import ComparedProperty
from netmox.synchronization.qemu.properties import QemuPropertyComparer
from virtualization.choices import VirtualMachineStatusChoices


class QemuStatusComparer(QemuPropertyComparer):
    id = "status"
    name = "Status"

    def compare(
            self,
            conn: ProxmoxConnection,
            node_name: str,
            vmid: int,
            netbox_instance: QemuReference,
            proxmox_instance: ProxmoxQemu
    ) -> ComparedProperty:
        netbox_value = self.get_netbox_value(conn, node_name, vmid) if netbox_instance is not None else None
        proxmox_value = self.get_proxmox_value(conn, node_name, vmid) if proxmox_instance is not None else None
        is_editable = netbox_instance is not None and proxmox_instance is not None
        is_match = self.is_match(netbox_value, proxmox_value)

        return ComparedProperty(
            id=self.id,
            name=self.name,
            netbox_value=get_badge_info(VirtualMachineStatusChoices, netbox_value),
            netbox_is_editable=proxmox_value is not None and is_editable and not is_match,
            proxmox_value=get_badge_info(ProxmoxVirtualMachineStatusChoices, proxmox_value),
            proxmox_is_editable=netbox_value is not None and is_editable and not is_match,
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

    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = get_proxmox_virtual_machine(conn, node_name, vmid)
        return vm.status

    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int):
        vm = QemuReference.find(conn.cluster, node_name, vmid).netbox_vm
        return vm.status

    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, proxmox_value):
        vm = QemuReference.find(conn.cluster, node_name, vmid).netbox_vm

        if proxmox_value == ProxmoxVirtualMachineStatusChoices.STATUS_RUNNING:
            vm.status = VirtualMachineStatusChoices.STATUS_ACTIVE
        elif proxmox_value == ProxmoxVirtualMachineStatusChoices.STATUS_STOPPED:
            vm.status = VirtualMachineStatusChoices.STATUS_OFFLINE
        else:
            raise ValueError(f"The value '{proxmox_value}' is not a valid Proxmox virtual machine status.")

        vm.save()

    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, vmid: int, netbox_value):
        if netbox_value == VirtualMachineStatusChoices.STATUS_ACTIVE:
            start_qemu(conn, node_name, vmid)
        elif netbox_value == VirtualMachineStatusChoices.STATUS_OFFLINE:
            stop_qemu(conn, node_name, vmid)
        else:
            raise ValueError(f"Cannot update QEMU status to '{netbox_value}'.")
