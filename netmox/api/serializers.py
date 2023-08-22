from dcim.api.nested_serializers import NestedDeviceRoleSerializer, NestedDeviceTypeSerializer
from netbox.api.fields import ChoiceField
from netmox.api.nested_serializers import NestedProxmoxConnectionSerializer
from virtualization.api.nested_serializers import NestedVirtualMachineSerializer, NestedClusterSerializer
from netbox.api.serializers import NetBoxModelSerializer

from netmox import models
from netmox.choices import NetmoxObjectChangeTypeChoices, NetmoxObjectChangeActionChoices


# Serializers must be named f'{model}Serializer' in order to be found by NetBox when using the edit or delete dialog.
# See get_serializer_for_model from /netbox/utilities/api.py.


class ProxmoxConnectionSerializer(NetBoxModelSerializer):
    cluster = NestedClusterSerializer
    device_role = NestedDeviceRoleSerializer
    device_type = NestedDeviceTypeSerializer

    class Meta:
        model = models.ProxmoxConnection
        fields = ('id', 'name', 'cluster', 'user', 'realm', 'token_name', 'token_value', 'verify_ssl', 'device_type',
                  'device_role', 'tags', 'custom_fields', 'created', 'last_updated')


class LxcReferenceSerializer(NetBoxModelSerializer):
    netbox_vm = NestedVirtualMachineSerializer

    class Meta:
        model = models.LxcReference
        fields = ('id', 'netbox_vm', 'proxmox_vmid', 'swap', 'tags', 'custom_fields', 'created', 'last_updated')


class QemuReferenceSerializer(NetBoxModelSerializer):
    netbox_vm = NestedVirtualMachineSerializer

    class Meta:
        model = models.QemuReference
        fields = ('id', 'netbox_vm', 'proxmox_vmid', 'tags', 'custom_fields', 'created', 'last_updated')


class NetmoxObjectChangeSerializer(NetBoxModelSerializer):
    action = ChoiceField(choices=NetmoxObjectChangeActionChoices, required=True)
    changed_object_type = ChoiceField(choices=NetmoxObjectChangeTypeChoices, required=True)
    connection = NestedProxmoxConnectionSerializer

    class Meta:
        model = models.NetmoxObjectChange
        fields = ('id', 'time', 'user', 'connection', 'action', 'changed_object_type', 'changed_object')
