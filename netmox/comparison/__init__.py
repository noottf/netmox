from enum import Enum
from dataclasses import dataclass


class Issue(Enum):
    NONE = 0
    MISMATCH = 1
    PROXMOX_MISSING = 2
    NETBOX_MISSING = 3


@dataclass
class ComparedAttribute:
    name: str
    netbox_value: str
    proxmox_value: str
    is_mismatch: bool

