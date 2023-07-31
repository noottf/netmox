from dataclasses import dataclass

from netmox.choices import ProxmoxVirtualMachineStatusChoices
from netmox.models import ProxmoxConnection
from netmox.proxmox_api import make_post_request, make_get_request, make_put_request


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


def get_qemu_config(conn: ProxmoxConnection, node: str, vmid: int):
    return make_get_request(conn, f"nodes/{node}/qemu/{vmid}/config")


def get_lxc_config(conn: ProxmoxConnection, node: str, vmid: int):
    return make_get_request(conn, f"nodes/{node}/lxc/{vmid}/config")


def update_lxc_config(conn: ProxmoxConnection, node: str, vmid: int, values: dict):
    config = make_get_request(conn, f"nodes/{node}/lxc/{vmid}/config")
    config.update(values)
    return make_put_request(conn, f"nodes/{node}/lxc/{vmid}/config", config)


def update_qemu_config(conn: ProxmoxConnection, node: str, vmid: int, values: dict):
    config = make_get_request(conn, f"nodes/{node}/qemu/{vmid}/config")
    config.update(values)
    return make_put_request(conn, f"nodes/{node}/qemu/{vmid}/config", config)
