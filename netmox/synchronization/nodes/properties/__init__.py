from abc import abstractmethod

from dcim.models import Device

from netmox.synchronization import ComparedProperty
from netmox.models import ProxmoxConnection
from netmox.proxmox_api.nodes import ProxmoxNode


class NodePropertyComparer:
    """
    A base class for comparing and updating properties of nodes (devices) between NetBox and Proxmox.

    Attributes:
        id (str): The ID of the property. This must be unique in order to not conflict with other properties. Use this
            id to access the property in node_comparison.html.
        name (str): The name of the node property to display to the user.
    """
    id: str
    name: str

    @abstractmethod
    def compare(self, netbox_node: Device, proxmox_node: ProxmoxNode) -> ComparedProperty:
        """
        Compares the specified property between a NetBox node and a Proxmox node.

        Args:
            netbox_node (Device): The node from NetBox.
            proxmox_node (ProxmoxNode): The node from Proxmox.

        Returns:
            ComparedProperty: An object representing the comparison result.
        """
        pass

    @abstractmethod
    def update_netbox(self, connection: ProxmoxConnection, node_name: str, proxmox_value: str):
        """
        Updates the specified property in NetBox with the value from Proxmox.

        Args:
            connection (ProxmoxConnection): The Proxmox connection object.
            node_name (str): The name of the node.
            proxmox_value (str): The value of the property from Proxmox.
        """
        pass

    @abstractmethod
    def update_proxmox(self, connection: ProxmoxConnection, node_name: str, netbox_value: str):
        """
        Updates the specified property in Proxmox with the value from NetBox.

        Args:
            connection (ProxmoxConnection): The Proxmox connection object.
            node_name (str): The name of the node.
            netbox_value (str): The value of the property from NetBox.
        """
        pass
