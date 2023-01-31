from django.db import models
from virtualization.models import Cluster
from netbox.models import NetBoxModel


class ProxmoxConnection(NetBoxModel):
    name = models.CharField(max_length=200)
    url = models.URLField()
    user = models.CharField(max_length=200)
    realm = models.CharField(max_length=200)
    token_name = models.CharField(max_length=200)
    token_value = models.CharField(max_length=200)
    cluster = models.ForeignKey(Cluster, on_delete=models.CASCADE)

