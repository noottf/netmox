import django_tables2 as tables

from netbox.tables import NetBoxTable, ChoiceFieldColumn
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
        fields = ('pk', 'id', 'name', 'cluster', 'host', 'username', 'realm', 'token_name', 'verify_ssl', 'actions')
        default_columns = ('name', 'cluster', 'host', 'username', 'realm', 'token_name', 'verify_ssl', 'actions')


class NetmoxObjectChangeTable(NetBoxTable):
    time = tables.Column(
        linkify=True,
    )

    connection = tables.Column(
        linkify=True
    )

    action = ChoiceFieldColumn()

    changed_object_type = ChoiceFieldColumn()

    class Meta(NetBoxTable.Meta):
        model = models.NetmoxObjectChange
        fields = ('pk', 'id', 'time', 'user_name', 'connection', 'action', 'changed_object_type', 'changed_object')
        default_columns = ('time', 'user_name', 'connection', 'action', 'changed_object_type', 'changed_object')
