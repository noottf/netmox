import django_tables2 as tables

from netbox.tables import NetBoxTable
from . import models


class ProxmoxConnectionTable(NetBoxTable):
    user = tables.Column(
        linkify=True
    )

    class Meta(NetBoxTable.Meta):
        model = models.ProxmoxConnection
        fields = ('pk', 'id', 'name', 'cluster', 'url', 'user', 'realm', 'token_name', 'actions')
        default_columns = ('name', 'cluster', 'url', 'user', 'realm', 'token_name', 'actions')
