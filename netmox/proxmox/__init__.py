import inspect

import requests
from netmox.models import ProxmoxConnection


def make_get_request(conn: ProxmoxConnection, path: str):
    """
    Sends a get request to the Proxmox API.

    Args:
        conn (ProxmoxConnection): The API to send the request to. A slash is appended to the URL if missing.
        path (str): The relative path of the endpoint. Should not start with a slash.

    Returns:
        The field 'data' of the decoded response.

    Raises:
        requests.HTTPError: If one occurs.
        requests.exceptions.JSONDecodeError: If the response body does not contain valid json.
    """
    url = conn.url

    if not url.endswith('/'):
        url += '/'

    response = requests.get(
        url=f'{url}{path}',
        headers={'Authorization': f'PVEAPIToken={conn.user}@{conn.realm}!{conn.token_name}={conn.token_value}'},
        verify=False
    )

    response.raise_for_status()
    return response.json()["data"]


def dict_to_class(dictionary, class_type):
    """
    Converts a dictionary to a class type. Keys that are not part of the class' signature are ignored.

    Args:
        dictionary: The dictionary to convert to a class instance.
        class_type: The class to convert the dictionary into.

    Returns:
         A new instance of ``class_type``.
    """
    for parameter in inspect.signature(class_type).parameters:
        if not parameter in dictionary:
            dictionary[parameter] = None

    return class_type(**{
        key: value for key, value in dictionary.items() if key in inspect.signature(class_type).parameters
    })
