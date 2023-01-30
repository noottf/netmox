import django_tables2 as tables

from netbox.tables import NetBoxTable
from .models import ProxmoxConnection


class ProxmoxConnectionTable(NetBoxTable):
    user = tables.Column(
        linkify=True
    )

    class Meta(NetBoxTable.Meta):
        model = ProxmoxConnection
        fields = ('pk', 'id', 'user', 'comments', 'actions')
        default_columns = ('name',)
