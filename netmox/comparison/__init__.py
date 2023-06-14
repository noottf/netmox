from dataclasses import dataclass
from enum import Enum


@dataclass
class ComparedProperty:
    name: str
    netbox_value: any
    proxmox_value: any
    is_match: bool


class Issue(Enum):
    NONE = 0
    MISMATCH = 1
    PROXMOX_MISSING = 2
    NETBOX_MISSING = 3
