from dataclasses import dataclass
from typing import Union

from netmox.choices import ProxmoxVirtualMachineStatusChoices, ProxmoxVirtualMachineTypeChoices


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
    virtualization_type: ProxmoxVirtualMachineTypeChoices
    node_name: str
    name: str
    vmid: int
    base_qemu: Union[ProxmoxQemu, None]
    base_lxc: Union[ProxmoxLxc, None]


