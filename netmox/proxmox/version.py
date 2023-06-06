from dataclasses import dataclass
from netmox.models import ProxmoxConnection
from netmox.proxmox import make_get_request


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
        release=str(data.get("release", None)),
        repoid=str(data.get("repoid", None)),
        version=str(data.get("version", None)),
        console=str(data.get("version", None)),
    )
