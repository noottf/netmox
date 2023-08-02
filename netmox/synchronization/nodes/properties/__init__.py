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
    def compare(
            self,
            conn: ProxmoxConnection,
            node_name: str,
            netbox_instance: Device,
            proxmox_instance: ProxmoxNode
    ) -> ComparedProperty:
        """
        Compares the specified property between a NetBox node and a Proxmox node.

        Args:
            conn: The Proxmox connection object.
            node_name: The name of the node (device).
            netbox_instance: The device on NetBox.
            proxmox_instance: The node on Proxmox.

        Returns:
            ComparedProperty: An object representing the comparison result.
        """
        netbox_value = self.get_netbox_value(conn, node_name) if netbox_instance is not None else None
        proxmox_value = self.get_proxmox_value(conn, node_name) if proxmox_instance is not None else None
        is_editable = netbox_instance is not None and proxmox_instance is not None
        is_match = self.is_match(netbox_value, proxmox_value)

        return ComparedProperty(
            id=self.id,
            name=self.name,
            netbox_value=netbox_value,
            netbox_is_editable=proxmox_value is not None and is_editable and not is_match,
            proxmox_value=proxmox_value,
            proxmox_is_editable=netbox_value is not None and is_editable and not is_match,
            is_match=is_match
        )

    @abstractmethod
    def is_match(self, netbox_value, proxmox_value) -> bool:
        """
        Check whether the values of the property are matching.

        Args:
            netbox_value: A string representation of the value on NetBox.
            proxmox_value: A string representation of the value on Proxmox.

        Returns:
            bool: Whether the values match or not.
        """
        pass

    @abstractmethod
    def get_netbox_value(self, conn: ProxmoxConnection, node_name: str) -> str:
        """
        Retrieves the value of the specified property from NetBox.

        Parameters:
            conn (ProxmoxConnection): The Proxmox connection object.
            node_name (str): The name of the node (device).
        Returns:
            str: The value of the property from NetBox.
        """
        pass

    @abstractmethod
    def get_proxmox_value(self, conn: ProxmoxConnection, node_name: str) -> str:
        """
        Retrieves the value of the specified property from Proxmox.

        Parameters:
            conn (ProxmoxConnection): The Proxmox connection object.
            node_name (str): The name of the node (device).
        Returns:
            str: The value of the property from Proxmox.
        """
        pass

    @abstractmethod
    def update_netbox_value(self, conn: ProxmoxConnection, node_name: str, proxmox_value: str):
        """
        Updates the specified property in NetBox with the value from Proxmox.

        Parameters:
            conn (ProxmoxConnection): The Proxmox connection object.
            node_name (str): The name of the node (device).
            proxmox_value (str): The value of the property from Proxmox.
        """
        pass

    @abstractmethod
    def update_proxmox_value(self, conn: ProxmoxConnection, node_name: str, netbox_value: str):
        """
        Updates the specified property in Proxmox with the value from NetBox.

        Parameters:
            conn (ProxmoxConnection): The Proxmox connection object.
            node_name (str): The name of the node (device).
            netbox_value (str): The value of the property from NetBox.
        """
        pass
