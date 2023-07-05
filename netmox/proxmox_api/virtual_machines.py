from dataclasses import dataclass
from typing import Optional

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
    def from_qemu(qemu: ProxmoxQemu, node_name: str):
        return ProxmoxVirtualMachine(
            virtualization_type=ProxmoxVirtualMachineTypeChoices.TYPE_QEMU,
            node_name=node_name,
            vmid=qemu.vmid,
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
    def from_lxc(lxc, node_name):
        return ProxmoxVirtualMachine(
            virtualization_type=ProxmoxVirtualMachineTypeChoices.TYPE_LXC,
            node_name=node_name,
            vmid=lxc.vmid,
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
