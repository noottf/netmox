from typing import List
from enum import Enum
from dataclasses import dataclass


class Issue(Enum):
    NONE = 0
    MISMATCH = 1
    PROXMOX_MISSING = 2
    NETBOX_MISSING = 3
    PROXMOX_DUPLICATE = 4
    NETBOX_DUPLICATE = 5


@dataclass
class VirtualMachineInfo:
    status: str
    name: str


@dataclass
class VirtualMachineComparison:
    netbox_variant: VirtualMachineInfo
    proxmox_variant: VirtualMachineInfo
    issue: Issue


@dataclass
class NodeInfo:
    status: str
    name: str


@dataclass
class NodeComparison:
    netbox_variant: NodeInfo
    proxmox_variant: NodeInfo
    virtual_machines: List[VirtualMachineComparison]
    issue: Issue
