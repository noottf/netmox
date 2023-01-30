from django.db import models
from netbox.models import NetBoxModel


class ProxmoxConnection(NetBoxModel):
    url = models.URLField()
    user = models.CharField(max_length=200)
    realm = models.CharField(max_length=200)
    token_name = models.CharField(max_length=200)
    token_value = models.CharField(max_length=200)

