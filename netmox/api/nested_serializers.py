from netbox.api.serializers import WritableNestedSerializer
from rest_framework import serializers
from netmox.models import ProxmoxConnection


class NestedProxmoxConnectionSerializer(WritableNestedSerializer):
    url = serializers.HyperlinkedIdentityField(view_name='plugins-api:netmox-api:proxmoxconnection-detail')

    class Meta:
        model = ProxmoxConnection
        fields = ['id', 'url', 'display']
