from rest_framework import serializers
from virtualization.api.serializers import NestedClusterSerializer

from netbox.api.serializers import NetBoxModelSerializer
from .. import models


class ProxmoxConnectionSerializer(NetBoxModelSerializer):

    cluster = NestedClusterSerializer

    class Meta:
        model = models.ProxmoxConnection
        fields = ('id', 'name', 'cluster', 'user', 'realm', 'token_name', 'token_value',
                  'tags', 'custom_fields', 'created', 'last_updated')
