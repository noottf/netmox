from typing import Optional
from traceback import print_exc
from django.db import models
from django.urls import reverse
from django.contrib.auth.models import User
from netbox.models import NetBoxModel
from utilities.querysets import RestrictedQuerySet
from virtualization.models import Cluster, VirtualMachine
from dcim.models import DeviceRole, DeviceType

from netmox.choices import NetmoxObjectChangeTypeChoices, NetmoxObjectChangeActionChoices, \
    NetmoxObjectChangePlatformChoices, get_badge_info


class ProxmoxConnection(NetBoxModel):
    """
    A model that represents a connection to a single proxmox cluster.

    Attributes:
        name (str): A custom name for the connection for identification.
        host (str): The full path to the Proxmox API webinterface.
        user (str): The name of the user used for authentification.
        realm (str): The realm of the user used for authentification.
        token_name (str): The name of the token used for authentification.
        user_name (str): The value of the token used for authentification.
        cluster (Cluster): The NetBox cluster to compare the Proxmox cluster to.
        verify_ssl (bool): Whether requests to the Proxmox VE API require SSL verification.
    """
    name = models.CharField(
        max_length=200,
        verbose_name="Name"
    )
    host = models.URLField(
        verbose_name="Host"
    )
    user = models.CharField(
        max_length=200,
        verbose_name="User"
    )
    realm = models.CharField(
        max_length=200,
        verbose_name="Realm"
    )
    token_name = models.CharField(
        max_length=200,
        verbose_name="API Token Name"
    )
    token_value = models.CharField(
        max_length=200,
        verbose_name="API Token Value"
    )
    verify_ssl = models.BooleanField(
        default=True,
        verbose_name="Verify SSL"
    )
    cluster = models.ForeignKey(
        to=Cluster,
        on_delete=models.CASCADE,
        verbose_name="Cluster"
    )
    device_role = models.ForeignKey(
        to=DeviceRole,
        on_delete=models.PROTECT,
        verbose_name="Device Role"
    )
    device_type = models.ForeignKey(
        to=DeviceType,
        on_delete=models.PROTECT,
        verbose_name="Device Type"
    )

    def get_absolute_url(self):
        """
        Get the absolute URL for this Proxmox connection. This method is required for builtin features such as
        allowing Tables to use linkify=True.

        Returns:
            str: The absolute URL.
        """
        return reverse('plugins:netmox:proxmoxconnection', args=[self.pk])

    def get_absolute_url_to_comparison(self):
        """
        Get the absolute URL for comparing the Proxmox cluster to the NetBox cluster.

        Returns:
            str: The absolute URL for the comparison.
        """
        return reverse('plugins:netmox:proxmoxconnection_comparison', args=[self.pk])

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']
        verbose_name = "Proxmox Connection"
        verbose_name_plural = "Proxmox Connections"


class LxcReference(NetBoxModel):
    netbox_vm = models.OneToOneField(
        to=VirtualMachine,
        on_delete=models.CASCADE,
        verbose_name="VM on Netbox"
    )
    proxmox_vmid = models.IntegerField(
        verbose_name="Proxmox VMID"
    )
    swap = models.PositiveIntegerField(
        blank=True,
        null=True,
        verbose_name='Swap (MB)'
    )

    @classmethod
    def find(cls, cluster: Cluster, node_name: str, vmid: int) -> 'LxcReference':
        """
        Get the LXC with a given vmid and node (device) name.

        Parameters:
            cluster (Cluster): The cluster to find this vm for.
            node_name (str): The name of the node.
            vmid (int): The Proxmox vmid of the vm.

        Returns:
            Optional[ProxmoxVirtualMachineReference]: The matching instance or None if no match is found.
        """
        queryset = cls.objects.filter(proxmox_vmid=vmid, netbox_vm__device__name=node_name, netbox_vm__cluster=cluster)

        return queryset.first()  # should never be multiple

    @classmethod
    def from_netbox_vm(cls, vm: VirtualMachine) -> 'LxcReference':
        """
        Get the LXC for a VirtualMachine on NetBox.

        Parameters:
            vm (VirtualMachine): The virtual machine on NetBox.

        Returns:
            Optional[ProxmoxVirtualMachineReference]: The matching instance or None if no match is found.
        """
        return cls.objects.filter(netbox_vm=vm).first()

    def __str__(self):
        return str(self.proxmox_vmid)

    class Meta:
        ordering = ['proxmox_vmid']
        verbose_name = "LXC reference"
        verbose_name_plural = "LXC references"


class QemuReference(NetBoxModel):
    netbox_vm = models.OneToOneField(
        to=VirtualMachine,
        on_delete=models.CASCADE,
        verbose_name="VM on Netbox"
    )
    proxmox_vmid = models.IntegerField(
        verbose_name="Proxmox VMID"
    )

    @classmethod
    def find(cls, cluster: Cluster, node_name: str, vmid: int) -> 'QemuReference':
        """
        Get the QEMU with a given vmid and node (device) name.

        Parameters:
            cluster (Cluster): The cluster to find this vm for.
            node_name (str): The name of the node.
            vmid (int): The Proxmox vmid of the vm.

        Returns:
            Optional[ProxmoxVirtualMachineReference]: The matching instance or None if no match is found.
        """
        queryset = cls.objects.filter(proxmox_vmid=vmid, netbox_vm__device__name=node_name, netbox_vm__cluster=cluster)

        return queryset.first()  # should never be multiple

    @classmethod
    def from_netbox_vm(cls, vm: VirtualMachine) -> 'QemuReference':
        """
        Get the QEMU for a VirtualMachine on NetBox.

        Parameters:
            vm (VirtualMachine): The virtual machine on NetBox.

        Returns:
            Optional[ProxmoxVirtualMachineReference]: The matching instance or None if no match is found.
        """
        return cls.objects.filter(netbox_vm=vm).first()

    def __str__(self):
        return str(self.proxmox_vmid)

    class Meta:
        ordering = ['proxmox_vmid']
        verbose_name = "QEMU reference"
        verbose_name_plural = "QEMU references"


class NetmoxObjectChange(models.Model):
    time = models.DateTimeField(
        auto_now_add=True,
        db_index=True,
        verbose_name="Time"
    )
    user = models.ForeignKey(
        to=User,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="User"
    )
    connection = models.ForeignKey(
        to=ProxmoxConnection,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="Connection",
    )
    action = models.CharField(
        max_length=50,
        choices=NetmoxObjectChangeActionChoices,
        verbose_name="Action"
    )
    platform = models.CharField(
        max_length=50,
        choices=NetmoxObjectChangePlatformChoices,
        verbose_name="Platform"
    )
    changed_object_type = models.CharField(
        max_length=50,
        choices=NetmoxObjectChangeTypeChoices,
        verbose_name="Type"
    )
    changed_object = models.CharField(
        max_length=200,
        verbose_name="Object"
    )
    changes = models.JSONField(
        blank=True,
        null=True
    )

    objects = RestrictedQuerySet.as_manager()

    def get_absolute_url(self):
        """
        Get the absolute URL for this object.

        Returns:
            str: The absolute URL.
        """
        return reverse('plugins:netmox:netmoxobjectchange', args=[self.pk])

    def get_action_badge(self):
        return get_badge_info(NetmoxObjectChangeActionChoices, self.action)

    def get_platform_badge(self):
        return get_badge_info(NetmoxObjectChangePlatformChoices, self.platform)

    def get_type_badge(self):
        return get_badge_info(NetmoxObjectChangeTypeChoices, self.changed_object_type)

    def get_action_color(self):
        return NetmoxObjectChangeActionChoices.colors.get(self.action)

    def get_platform_color(self):
        return NetmoxObjectChangePlatformChoices.colors.get(self.platform)

    def get_changed_object_type_color(self):
        return NetmoxObjectChangeTypeChoices.colors.get(self.changed_object_type)

    def __str__(self):
        try:
            return f'{self.get_type_badge().display} {self.get_action_badge().choice}d on {self.get_platform_badge().display} by {self.user}'
        except Exception as e:
            print("Could not construct name for NetmoxObjectChange instance.")
            print_exc()
            return f'Netmox Object Change ({self.pk})'

    class Meta:
        ordering = ['-time']
        verbose_name = "Netmox Object Change"
        verbose_name_plural = "Netmox Object Changes"