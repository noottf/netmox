from dataclasses import dataclass
from netmox.models import ProxmoxConnection
from netmox.proxmox_api import make_get_request, get_typed


@dataclass()
class ProxmoxVersion:
    release: str
    repoid: str
    version: str
    console: str


def get_version(conn: ProxmoxConnection) -> ProxmoxVersion:
    """
    Get the version information of the Proxmox instance.

    Arguments:
        conn (ProxmoxConnection): The Proxmox instance to communicate with.

    Returns:
        The version information of the Proxmox instance.

    Raises:
        requests.exceptions.RequestException: If one occurs.
    """
    data = make_get_request(conn, 'version/')
    return ProxmoxVersion(
        release=get_typed(data, "release", str),
        repoid=get_typed(data, "repoid", str),
        version=get_typed(data, "version", str),
        console=get_typed(data, "console", str),
    )
