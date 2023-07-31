from extras.choices import ObjectChangeActionChoices
from netbox.api.fields import ChoiceField
from netmox.api.nested_serializers import NestedProxmoxConnectionSerializer
from virtualization.api.nested_serializers import NestedVirtualMachineSerializer, NestedClusterSerializer
from netbox.api.serializers import NetBoxModelSerializer

from netmox import models
from netmox.choices import ProxmoxVirtualMachineTypeChoices, NetmoxObjectChangeTypeChoices, \
    NetmoxObjectChangeActionChoices


# Serializers must be named f'{model}Serializer' in order to be found by NetBox when using the edit or delete dialog.
# See get_serializer_for_model from /netbox/utilities/api.py.


class ProxmoxConnectionSerializer(NetBoxModelSerializer):
    cluster = NestedClusterSerializer

    class Meta:
        model = models.ProxmoxConnection
        fields = ('id', 'name', 'cluster', 'user', 'realm', 'token_name', 'token_value', 'verify_ssl',
                  'tags', 'custom_fields', 'created', 'last_updated')


class ProxmoxVirtualMachineReferenceSerializer(NetBoxModelSerializer):
    netbox_vm = NestedVirtualMachineSerializer
    virtualization_type = ChoiceField(choices=ProxmoxVirtualMachineTypeChoices, required=False)

    class Meta:
        model = models.ProxmoxVirtualMachineReference
        fields = ('id', 'netbox_vm', 'proxmox_vmid', 'virtualization_type',
                  'tags', 'custom_fields', 'created', 'last_updated')


class NetmoxObjectChangeSerializer(NetBoxModelSerializer):
    action = ChoiceField(choices=NetmoxObjectChangeActionChoices, required=True)
    changed_object_type = ChoiceField(choices=NetmoxObjectChangeTypeChoices, required=True)
    connection = NestedProxmoxConnectionSerializer

    class Meta:
        model = models.NetmoxObjectChange
        fields = ('id', 'time', 'user', 'connection', 'action', 'changed_object_type', 'changed_object')
