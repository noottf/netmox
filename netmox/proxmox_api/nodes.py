from dataclasses import dataclass
from typing import List

from netmox.choices import ProxmoxNodeStatusChoices
from netmox.models import ProxmoxConnection
from netmox.proxmox_api import make_get_request, get_typed, make_put_request
from netmox.proxmox_api.virtual_machines import ProxmoxQemu, ProxmoxLxc


@dataclass()
class ProxmoxNode:
    """
    Represents a Proxmox node.

    Attributes:
        conn (ProxmoxConnection): The Proxmox VE instance this node is on.
        node (str): The name of the node.
        status (ProxmoxNodeStatusChoices): The status of the node.
        cpu (float): The current CPU usage of the node.
        level (str): The level of the node.
        maxcpu (int): The maximum CPU limit of the node.
        maxmem (int): The maximum memory limit of the node.
        mem (int): The current memory usage of the node.
        ssl_fingerprint (str): The SSL fingerprint of the node.
        uptime (int): The uptime of the node.
    """
    conn: ProxmoxConnection
    node: str
    status: ProxmoxNodeStatusChoices
    cpu: float
    level: str
    maxcpu: int
    maxmem: int
    mem: int
    ssl_fingerprint: str
    uptime: int


def get_node_list(conn: ProxmoxConnection) -> List[ProxmoxNode]:
    """Get a list of all nodes on a Proxmox cluster.

    Args:
        conn (ProxmoxConnection): The Proxmox VE API to communicate with.

    Returns:
        List[ProxmoxNode]: A list of nodes.
    """
    data = make_get_request(conn, 'nodes/')
    nodes = [ProxmoxNode(
        conn=conn,
        node=get_typed(node, "node", str),
        status=get_typed(node, "status", str),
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
    """
    Get the list of QEMU virtual machines of a specific node.

    Args:
        conn (ProxmoxConnection): The Proxmox VE API to communicate with.
        node (str): The name of the node.

    Returns:
        List[ProxmoxQemu]: A list of QEMU virtual machines.
    """
    data = make_get_request(conn, f'nodes/{node}/qemu')
    vms = [ProxmoxQemu(
        status=get_typed(vm, "status", str),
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


def get_proxmox_node(conn: ProxmoxConnection, node_name: str) -> ProxmoxNode:
    nodes = get_node_list(conn)
    return next((node for node in nodes if node.node == node_name), None)


def get_node_config(conn: ProxmoxConnection, node: str):
    return make_get_request(conn, f"nodes/{node}/config")


def update_node_config(conn: ProxmoxConnection, node: str, config: dict):
    return make_put_request(conn, f"nodes/{node}/config", config)


def get_proxmox_qemu(conn: ProxmoxConnection, node: str, vmid: int) -> ProxmoxQemu:
    qemus = get_qemu_list_for_node(conn, node)
    return next((qemu for qemu in qemus if qemu.vmid == vmid), None)


def get_proxmox_lxc(conn: ProxmoxConnection, node: str, vmid: int) -> ProxmoxLxc:
    lxcs = get_lxc_list_for_node(conn, node)
    return next((lxc for lxc in lxcs if lxc.vmid == vmid), None)


def get_lxc_list_for_node(conn: ProxmoxConnection, node: str) -> List[ProxmoxLxc]:
    """
    Get the list of LXC containers of a specific node.

    Args:
        conn (ProxmoxConnection): The Proxmox VE API to communicate with.
        node (str): The name of the node.

    Returns:
        List[ProxmoxLxc]: A list of LXC containers.
    """
    data = make_get_request(conn, f'nodes/{node}/lxc')
    vms = [ProxmoxLxc(
        status=get_typed(vm, "status", str),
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
