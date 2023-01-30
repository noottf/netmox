from netbox.forms import NetBoxModelForm
from . import models


class ProxmoxConnectionForm(NetBoxModelForm):
    class Meta:
        model = models.ProxmoxConnection
        fields = ('name', 'url', 'user', 'realm', 'token_name', 'token_value')
