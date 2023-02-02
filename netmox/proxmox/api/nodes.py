from dataclasses import dataclass
from enum import Enum
from typing import List
from netmox.models import ProxmoxConnection
from netmox.proxmox.api import make_get_request, dict_to_class


class ProxmoxNodeStatus(Enum):
    ONLINE = 'online'
    OFFLINE = 'offline'
    UNKNOWN = 'unknown'


@dataclass()
class ProxmoxNode:
    node: str
    status: str #todo make enum
    cpu: float
    level: str
    maxcpu: int
    maxmem: int
    mem: int
    ssl_fingerprint: str
    uptime: int


def get_nodes(conn: ProxmoxConnection) -> List[ProxmoxNode]:
    data = make_get_request(conn, 'nodes/')
    nodes = [dict_to_class(node, ProxmoxNode) for node in data]
    return nodes
