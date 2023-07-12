from netbox.forms import NetBoxModelForm
from netmox import models


class ProxmoxConnectionForm(NetBoxModelForm):
    class Meta:
        model = models.ProxmoxConnection
        fields = ('name', 'cluster', 'host', 'user', 'realm', 'token_name', 'token_value', 'verify_ssl')


class ProxmoxVirtualMachineReferenceForm(NetBoxModelForm):
    class Meta:
        model = models.ProxmoxVirtualMachineReference
        fields = ('netbox_vm', 'proxmox_vmid', 'virtualization_type')
