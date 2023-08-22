from netbox.forms import NetBoxModelForm
from netmox import models


class ProxmoxConnectionForm(NetBoxModelForm):
    class Meta:
        model = models.ProxmoxConnection
        fields = ('name', 'cluster', 'host', 'user', 'realm', 'token_name', 'token_value', 'verify_ssl', 'device_type',
                  'device_role')


class LxcReferenceForm(NetBoxModelForm):
    class Meta:
        model = models.LxcReference
        fields = ('netbox_vm', 'proxmox_vmid', 'swap')


class QemuReferenceForm(NetBoxModelForm):
    class Meta:
        model = models.QemuReference
        fields = ('netbox_vm', 'proxmox_vmid')
