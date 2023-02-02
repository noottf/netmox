from dataclasses import dataclass
from netmox.models import ProxmoxConnection
from netmox.proxmox.api import make_get_request, dict_to_class


@dataclass()
class ProxmoxVersion:
    release: str
    repoid: str
    version: str
    # console: str #todo


def get_version(conn: ProxmoxConnection) -> ProxmoxVersion:
    data = make_get_request(conn, 'version/')
    return dict_to_class(data, ProxmoxVersion)
