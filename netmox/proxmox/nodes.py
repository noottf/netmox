from dataclasses import dataclass
from enum import Enum
from typing import List, Union

from netmox.choices import ProxmoxVirtualMachineTypeChoices
from netmox.models import ProxmoxConnection
from netmox.proxmox import make_get_request, get_typed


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
    status: ProxmoxNodeStatus
    cpu: float
    level: str
    maxcpu: int
    maxmem: int
    mem: int
    ssl_fingerprint: str
    uptime: int


@dataclass()
class ProxmoxQemu:
    status: ProxmoxVirtualMachineStatus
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
    status: ProxmoxVirtualMachineStatus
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
    virtualization_type: ProxmoxVirtualMachineTypeChoices
    node_name: str
    name: str
    vmid: int
    base_qemu: Union[ProxmoxQemu, None]
    base_lxc: Union[ProxmoxLxc, None]


def get_node_list(conn: ProxmoxConnection) -> List[ProxmoxNode]:
    data = make_get_request(conn, 'nodes/')
    nodes = [ProxmoxNode(
        node=get_typed(node, "node", str),
        status=get_typed(node, "status", ProxmoxNodeStatus),
        cpu=get_typed(node, "cpu", float),
        level=get_typed(node, "level", str),
        maxcpu=get_typed(node, "maxcpu", int),
        maxmem=get_typed(node, "maxmem", int),
        mem=get_typed(node, "mem", int),
        ssl_fingerprint=get_typed(node, "ssl_fingerprint", str),
        uptime=get_typed(node, "uptime", int),
    ) for node in data]
    return nodes


def get_qemu_list_for_node(conn: ProxmoxConnection, node: str) -> List[ProxmoxQemu]:
    data = make_get_request(conn, f'nodes/{node}/qemu')
    vms = [ProxmoxQemu(
        status=get_typed(vm, "status", ProxmoxVirtualMachineStatus),
        vmid=get_typed(vm, "vmid", int),
        cpus=get_typed(vm, "cpus", float),
        lock=get_typed(vm, "lock", str),
        maxdisk=get_typed(vm, "maxdisk", int),
        maxmem=get_typed(vm, "maxmem", int),
        name=get_typed(vm, "name", str),
        pid=get_typed(vm, "pid", int),
        qmpstatus=get_typed(vm, "qmpstatus", str),
        running_machine=get_typed(vm, "running_machine", str),
        running_qemu=get_typed(vm, "running_qemu", str),
        tags=get_typed(vm, "tags", str),
        uptime=get_typed(vm, "uptime", str),
    ) for vm in data]
    return vms


def get_lxc_list_for_node(conn: ProxmoxConnection, node: str) -> List[ProxmoxLxc]:
    data = make_get_request(conn, f'nodes/{node}/lxc')
    vms = [ProxmoxLxc(
        status=get_typed(vm, "status", ProxmoxVirtualMachineStatus),
        vmid=get_typed(vm, "vmid", int),
        cpus=get_typed(vm, "cpus", float),
        lock=get_typed(vm, "lock", str),
        maxdisk=get_typed(vm, "maxdisk", int),
        maxmem=get_typed(vm, "maxmem", int),
        maxswap=get_typed(vm, "maxswap", int),
        name=get_typed(vm, "name", str),
        tags=get_typed(vm, "tags", str),
        uptime=get_typed(vm, "uptime", str),
    ) for vm in data]
    return vms


def get_vm_list_for_node(conn: ProxmoxConnection, node: str):
    vms = []

    for qemu in get_qemu_list_for_node(conn, node):
        vms.append(ProxmoxVirtualMachine(
            virtualization_type=ProxmoxVirtualMachineTypeChoices.TYPE_QEMU,
            node_name=node,
            vmid=qemu.vmid,
            name=qemu.name,
            base_qemu=qemu,
            base_lxc=None
        ))
    for lxc in get_lxc_list_for_node(conn, node):
        vms.append(ProxmoxVirtualMachine(
            virtualization_type=ProxmoxVirtualMachineTypeChoices.TYPE_LXC,
            node_name=node,
            vmid=lxc.vmid,
            name=lxc.name,
            base_qemu=None,
            base_lxc=lxc
        ))

    return vms


def get_vms(conn: ProxmoxConnection) -> List[ProxmoxVirtualMachine]:
    nodes = get_node_list(conn)
    vms = []

    for node in nodes:
        vms.extend(get_vm_list_for_node(conn, node.node))

    return vms
