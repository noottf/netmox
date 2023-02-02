import inspect

import requests
from netmox.models import ProxmoxConnection


def make_get_request(conn: ProxmoxConnection, path: str):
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
    return class_type(**{
        key: value for key, value in dictionary.items() if key in inspect.signature(class_type).parameters
    })
