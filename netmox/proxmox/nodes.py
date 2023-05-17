from dataclasses import dataclass
from enum import Enum
from typing import List
from netmox.models import ProxmoxConnection
from netmox.proxmox import make_get_request, dict_to_class


class ProxmoxVirtualMachineStatus(Enum):
    STATUS_STOPPED = 'stopped'
    STATUS_RUNNING = 'running'


class ProxmoxNodeStatus(Enum):
    ONLINE = 'online'
    OFFLINE = 'offline'
    UNKNOWN = 'unknown'


@dataclass()
class ProxmoxNode:
    node: str
    status: str  # todo make enum
    cpu: float
    level: str
    maxcpu: int
    maxmem: int
    mem: int
    ssl_fingerprint: str
    uptime: int


@dataclass()
class ProxmoxVirtualMachine:
    status: str
    vmid: int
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


def get_nodes(conn: ProxmoxConnection) -> List[ProxmoxNode]:
    data = make_get_request(conn, 'nodes/')
    nodes = [dict_to_class(node, ProxmoxNode) for node in data]
    return nodes


def get_virtual_machines(conn: ProxmoxConnection, node: str) -> List[ProxmoxVirtualMachine]:
    data = make_get_request(conn, f'nodes/{node}/qemu')
    vms = [dict_to_class(vm, ProxmoxVirtualMachine) for vm in data]
    return vms
