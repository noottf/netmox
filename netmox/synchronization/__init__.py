from dataclasses import dataclass


@dataclass
class ComparedProperty:
    id: str
    name: str
    netbox_value: any
    netbox_is_editable: bool
    proxmox_value: any
    proxmox_is_editable: bool
    is_match: bool
