import dataclasses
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


def convert_value(value, parameter_type):
    """
    Attempts to convert the value to the specified parameter type. Some values, such as the vmid of a container may be a
    string instead of a number when receiving a JSON response from the Proxmox VE API.
    """
    if value is None or type(value) == parameter_type:
        return value
    elif parameter_type is str:
        return str(value)
    elif parameter_type is int:
        return int(value)
    elif parameter_type is float:
        return float(value)
    else:
        return value


def dict_to_class(dictionary, class_type):
    """
    Converts a dictionary to a class type. Keys that are not part of the class' signature are ignored.

    Args:
        dictionary: The dictionary to convert to a class instance.
        class_type: The class to convert the dictionary into.

    Returns:
         A new instance of ``class_type``.
    """
    fields = dataclasses.fields(class_type)

    for field in fields:
        parameter = field.name
        parameter_type = field.type

        if parameter not in dictionary:
            dictionary[parameter] = None

        dictionary[parameter] = convert_value(dictionary[parameter], parameter_type)

    return class_type(**{
        key: value for key, value in dictionary.items() if key in inspect.signature(class_type).parameters
    })
