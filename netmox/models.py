from django.db import models
from virtualization.models import Cluster
from netbox.models import NetBoxModel
from django.urls import reverse


class ProxmoxConnection(NetBoxModel):
    """
    A model that represents a connection to a single proxmox cluster.

    Attributes:
        name (str): A custom name for the connection for identification.
        url (str): The full path to the Proxmox API. Should not end in a slash.
        user (str): The name of the user used for authentification.
        realm (str): The realm of the user used for authentification.
        token_name (str): The name of the token used for authentification.
        user_name (str): The value of the token used for authentification.
        cluster (Cluster): The NetBox cluster to compare the Proxmox cluster to.
    """
    name = models.CharField(max_length=200)
    url = models.URLField()
    user = models.CharField(max_length=200)
    realm = models.CharField(max_length=200)
    token_name = models.CharField(max_length=200)
    token_value = models.CharField(max_length=200)
    cluster = models.ForeignKey(Cluster, on_delete=models.CASCADE)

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
