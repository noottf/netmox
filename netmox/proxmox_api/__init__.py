from typing import Callable

import requests

from netmox.models import ProxmoxConnection


def api_url(host: str, api_path: str) -> str:
    if not host.endswith('/'):
        host += '/'

    return f'{host}api2/json/{api_path}'


def url_to_proxmox_lxc_ui(conn: ProxmoxConnection, vmid: int):
    host = conn.host

    if not host.endswith('/'):
        host += '/'

    return f'{host}#v1:0:=lxc%2F{vmid}'


def url_to_proxmox_qemu_ui(conn: ProxmoxConnection, vmid: int):
    host = conn.host

    if not host.endswith('/'):
        host += '/'

    return f'{host}#v1:0:=qemu%2F{vmid}'


def url_to_proxmox_node_ui(conn: ProxmoxConnection, node_name: str) -> str:
    host = conn.host

    if not host.endswith('/'):
        host += '/'

    return f'{host}#v1:0:=node%2F{node_name}'


def make_get_request(conn: ProxmoxConnection, path: str):
    """
    Sends a get request to the Proxmox API.

    Arguments:
        conn (ProxmoxConnection): The API to send the request to. A slash is appended to the URL if missing.
        path (str): The relative path of the endpoint. Should not start with a slash.

    Returns:
        The field 'data' of the decoded response.

    Raises:
        requests.exceptions.RequestException: If one occurs.
    """
    host = conn.host

    response = requests.get(
        url=api_url(host, path),
        headers={'Authorization': f'PVEAPIToken={conn.user}@{conn.realm}!{conn.token_name}={conn.token_value}'},
        verify=conn.verify_ssl
    )

    response.raise_for_status()
    return response.json()["data"]


def make_post_request(conn: ProxmoxConnection, path: str, data: dict = None):
    """
    Sends a post request to the Proxmox API.

    Arguments:
        conn (ProxmoxConnection): The API to send the request to. A slash is appended to the URL if missing.
        path (str): The relative path of the endpoint. Should not start with a slash.
        data (dict): Data to send within the body.

    Returns:
        The field 'data' of the decoded response.

    Raises:
        requests.exceptions.RequestException: If one occurs.
    """
    host = conn.host

    response = requests.post(
        url=api_url(host, path),
        headers={'Authorization': f'PVEAPIToken={conn.user}@{conn.realm}!{conn.token_name}={conn.token_value}'},
        verify=conn.verify_ssl,
        data=data
    )

    response.raise_for_status()
    return response.json()["data"]


def make_put_request(conn: ProxmoxConnection, path: str, data: dict = None):
    """
    Sends a put request to the Proxmox API.

    Arguments:
        conn (ProxmoxConnection): The API to send the request to. A slash is appended to the URL if missing.
        path (str): The relative path of the endpoint. Should not start with a slash.
        data (dict): Data to send within the body.

    Returns:
        The field 'data' of the decoded response.

    Raises:
        requests.exceptions.RequestException: If one occurs.
    """
    host = conn.host

    response = requests.put(
        url=api_url(host, path),
        headers={'Authorization': f'PVEAPIToken={conn.user}@{conn.realm}!{conn.token_name}={conn.token_value}'},
        verify=conn.verify_ssl,
        data=data
    )

    response.raise_for_status()
    return response.json()["data"]


def get_typed(dictionary: dict, key: str, convert: Callable):
    """
    Retrieves an attribute out of a dictionary and convert it to a type.

    Arguments:
        dictionary (dict): The dictionary to get the attribute from.
        key (str): The key of the attribute.
        convert (Callable): A function for converting the value.

    Returns:
        The type to convert to or None if it fails.
    """
    if dictionary is None or key not in dictionary or dictionary[key] is None:
        return None
    try:
        return convert(dictionary[key])
    except TypeError:
        return None