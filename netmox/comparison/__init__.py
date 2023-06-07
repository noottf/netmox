from enum import Enum


class Issue(Enum):
    NONE = 0
    MISMATCH = 1
    PROXMOX_MISSING = 2
    NETBOX_MISSING = 3

