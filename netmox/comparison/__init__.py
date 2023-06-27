from dataclasses import dataclass


@dataclass
class ComparedProperty:
    id: str
    name: str
    netbox_value: any
    proxmox_value: any
    is_match: bool
