import django_tables2 as tables
from django.conf import settings

from netbox.tables import NetBoxTable, ChoiceFieldColumn, ActionsColumn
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
        fields = ('pk', 'id', 'name', 'cluster', 'host', 'username', 'realm', 'token_name', 'verify_ssl', 'device_type',
                  'device_role', 'actions')
        default_columns = ('name', 'cluster', 'host', 'username', 'realm', 'token_name', 'verify_ssl', 'device_type',
                           'device_role', 'actions')


class NetmoxObjectChangeTable(NetBoxTable):
    time = tables.DateTimeColumn(
        linkify=True,
        format=settings.SHORT_DATETIME_FORMAT
    )

    connection = tables.Column(
        linkify=True
    )

    action = ChoiceFieldColumn()

    platform = ChoiceFieldColumn()

    changed_object_type = ChoiceFieldColumn()

    actions = ActionsColumn(
        actions=()
    )

    class Meta(NetBoxTable.Meta):
        model = models.NetmoxObjectChange
        fields = ('pk', 'id', 'time', 'user', 'connection', 'action', 'platform', 'changed_object_type',
                  'changed_object')
        default_columns = ('time', 'user', 'connection', 'action', 'platform', 'changed_object_type', 'changed_object')
