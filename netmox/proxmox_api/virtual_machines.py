from dataclasses import dataclass
from typing import Optional

from netmox.choices import ProxmoxVirtualMachineStatusChoices, ProxmoxVirtualMachineTypeChoices
from netmox.models import ProxmoxConnection
from netmox.proxmox_api import url_to_vm_ui, make_post_request, make_get_request, make_put_request


@dataclass()
class ProxmoxQemu:
    status: ProxmoxVirtualMachineStatusChoices
    vmid: int
    cpus: float
    lock: str
    maxdisk: int
    maxmem: int
    name: str
    pid: int
    qmpstatus: str
    running_machine: str
    running_qemu: str
    tags: str
    uptime: str


@dataclass()
class ProxmoxLxc:
    status: ProxmoxVirtualMachineStatusChoices
    vmid: int
    cpus: float
    lock: str
    maxdisk: int
    maxmem: int
    maxswap: int
    name: str
    tags: str
    uptime: str


@dataclass()
class ProxmoxVirtualMachine:
    conn: ProxmoxConnection
    node_name: str
    vmid: int
    virtualization_type: ProxmoxVirtualMachineTypeChoices

    name: str
    status: ProxmoxVirtualMachineStatusChoices
    cpus: float
    lock: str
    maxdisk: int
    maxmem: int
    tags: str
    uptime: str

    base_qemu: Optional[ProxmoxQemu]
    base_lxc: Optional[ProxmoxLxc]

    @staticmethod
    def from_qemu(qemu: ProxmoxQemu, node_name: str, conn: ProxmoxConnection):
        return ProxmoxVirtualMachine(
            conn=conn,
            node_name=node_name,
            vmid=qemu.vmid,
            virtualization_type=ProxmoxVirtualMachineTypeChoices.TYPE_QEMU,
            name=qemu.name,
            status=qemu.status,
            cpus=qemu.cpus,
            lock=qemu.lock,
            maxdisk=qemu.maxdisk,
            maxmem=qemu.maxmem,
            tags=qemu.tags,
            uptime=qemu.uptime,
            base_qemu=qemu,
            base_lxc=None
        )

    @staticmethod
    def from_lxc(lxc: ProxmoxLxc, node_name: str, conn: ProxmoxConnection):
        return ProxmoxVirtualMachine(
            conn=conn,
            node_name=node_name,
            vmid=lxc.vmid,
            virtualization_type=ProxmoxVirtualMachineTypeChoices.TYPE_LXC,
            name=lxc.name,
            status=lxc.status,
            cpus=lxc.cpus,
            lock=lxc.lock,
            maxdisk=lxc.maxdisk,
            maxmem=lxc.maxmem,
            tags=lxc.tags,
            uptime=lxc.uptime,
            base_qemu=None,
            base_lxc=lxc
        )

    def get_absolute_url(self):
        return url_to_vm_ui(self.conn.host, str(self.virtualization_type), self.vmid)


def create_lxc(conn: ProxmoxConnection, node: str, vmid: int, name: str):
    data = {
        'vmid': vmid,
        'hostname': name,
        'ostemplate': 'local:vztmpl/ubuntu-20.04-standard_20.04-1_amd64.tar.gz',
        'rootfs': 'local-zfs:8'
    }
    return make_post_request(conn, f"nodes/{node}/lxc/", data)


def create_qemu(conn: ProxmoxConnection, node: str, vmid: int, name: str):
    data = {
        'vmid': vmid,
        'hostname': name,
    }
    return make_post_request(conn, f"nodes/{node}/qemu", data)


def start_lxc(conn: ProxmoxConnection, node: str, vmid: int):
    return make_post_request(conn, f"nodes/{node}/lxc/{vmid}/status/start")


def start_qemu(conn: ProxmoxConnection, node: str, vmid: int):
    return make_post_request(conn, f"nodes/{node}/qemu/{vmid}/status/start")


def stop_lxc(conn: ProxmoxConnection, node: str, vmid: int):
    return make_post_request(conn, f"nodes/{node}/lxc/{vmid}/status/stop")


def stop_qemu(conn: ProxmoxConnection, node: str, vmid: int):
    return make_post_request(conn, f"nodes/{node}/qemu/{vmid}/status/stop")


def get_vm_config(
        conn: ProxmoxConnection,
        node: str,
        vmid: int,
        virtualization_type: ProxmoxVirtualMachineTypeChoices,
):
    if virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_LXC:
        return make_get_request(conn, f"nodes/{node}/lxc/{vmid}/config")
    elif virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_QEMU:
        return make_get_request(conn, f"nodes/{node}/qemu/{vmid}/config")
    else:
        raise ValueError(f"The value '{virtualization_type}' is not a known virtual machine type.")


def get_qemu_config(conn: ProxmoxConnection, node: str, vmid: int):
    return make_get_request(conn, f"nodes/{node}/qemu/{vmid}/config")


def get_lxc_config(conn: ProxmoxConnection, node: str, vmid: int):
    return make_get_request(conn, f"nodes/{node}/lxc/{vmid}/config")


def update_vm_config(
        conn: ProxmoxConnection,
        node: str,
        vmid: int,
        virtualization_type: ProxmoxVirtualMachineTypeChoices,
        values: dict
):
    if virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_LXC:
        update_lxc_config(conn, node, vmid, values)
    elif virtualization_type == ProxmoxVirtualMachineTypeChoices.TYPE_QEMU:
        update_qemu_config(conn, node, vmid, values)
    else:
        raise ValueError(f"The value '{virtualization_type}' is not a known virtual machine type.")


def update_lxc_config(conn: ProxmoxConnection, node: str, vmid: int, values: dict):
    config = make_get_request(conn, f"nodes/{node}/lxc/{vmid}/config")
    config.update(values)
    return make_put_request(conn, f"nodes/{node}/lxc/{vmid}/config", config)


def update_qemu_config(conn: ProxmoxConnection, node: str, vmid: int, values: dict):
    config = make_get_request(conn, f"nodes/{node}/qemu/{vmid}/config")
    config.update(values)
    return make_put_request(conn, f"nodes/{node}/qemu/{vmid}/config", config)
