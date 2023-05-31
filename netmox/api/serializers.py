from netbox.api.fields import ChoiceField
from virtualization.api.nested_serializers import NestedVirtualMachineSerializer, NestedClusterSerializer
from netbox.api.serializers import NetBoxModelSerializer

from netmox import models
from netmox.choices import ProxmoxVirtualMachineTypeChoices


# Serializers must be named f'{model}Serializer' in order to be found by NetBox when using the edit or delete dialog.
# See get_serializer_for_model from /netbox/utilities/api.py.


class ProxmoxConnectionSerializer(NetBoxModelSerializer):
    cluster = NestedClusterSerializer

    class Meta:
        model = models.ProxmoxConnection
        fields = ('id', 'name', 'cluster', 'user', 'realm', 'token_name', 'token_value',
                  'tags', 'custom_fields', 'created', 'last_updated')


class ProxmoxVirtualMachineReferenceSerializer(NetBoxModelSerializer):
    netbox_vm = NestedVirtualMachineSerializer
    virtualization_type = ChoiceField(choices=ProxmoxVirtualMachineTypeChoices, required=False)

    class Meta:
        model = models.ProxmoxVirtualMachineReference
        fields = ('id', 'netbox_vm', 'proxmox_vmid', 'virtualization_type',
                  'tags', 'custom_fields', 'created', 'last_updated')
