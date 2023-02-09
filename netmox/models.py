from django.db import models
from virtualization.models import Cluster
from netbox.models import NetBoxModel
from django.urls import reverse


class ProxmoxConnection(NetBoxModel):
    name = models.CharField(max_length=200)
    url = models.URLField()
    user = models.CharField(max_length=200)
    realm = models.CharField(max_length=200)
    token_name = models.CharField(max_length=200)
    token_value = models.CharField(max_length=200)
    cluster = models.ForeignKey(Cluster, on_delete=models.CASCADE)

    def get_absolute_url(self):
        return reverse('plugins:netmox:proxmoxconnection', args=[self.pk])

    def get_absolute_url_to_comparison(self):
        return reverse('plugins:netmox:proxmoxconnection_comparison', args=[self.pk])

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']
