from dataclasses import dataclass


@dataclass
class ComparedProperty:
    name: str
    netbox_value: any
    proxmox_value: any
    is_match: bool
