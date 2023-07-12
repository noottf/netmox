import django_tables2 as tables

from netbox.tables import NetBoxTable
from . import models


class ProxmoxConnectionTable(NetBoxTable):
    name = tables.Column(
        linkify=True,
    )

    cluster = tables.Column(
        linkify=True,
    )

    class Meta(NetBoxTable.Meta):
        model = models.ProxmoxConnection
        fields = ('pk', 'id', 'name', 'cluster', 'host', 'user', 'realm', 'token_name', 'verify_ssl', 'actions')
        default_columns = ('name', 'cluster', 'host', 'user', 'realm', 'token_name', 'verify_ssl', 'actions')
