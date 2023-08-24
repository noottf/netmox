import django_tables2 as tables
from django.conf import settings

from core.models import Job
from netbox.tables import NetBoxTable, ChoiceFieldColumn, ActionsColumn, columns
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


class NetmoxJobTable(NetBoxTable):
    id = tables.Column(
        linkify=True
    )
    object = tables.Column(
        linkify=True
    )
    status = columns.ChoiceFieldColumn()
    created = columns.DateTimeColumn()
    scheduled = columns.DateTimeColumn()
    interval = columns.DurationColumn()
    started = columns.DateTimeColumn()
    completed = columns.DateTimeColumn()
    actions = columns.ActionsColumn(
        actions=('delete',)
    )

    class Meta(NetBoxTable.Meta):
        model = Job
        fields = (
            'pk', 'id', 'object_type', 'object', 'name', 'status', 'created', 'scheduled', 'interval', 'started',
            'completed', 'user', 'job_id',
        )
        default_columns = (
            'pk', 'id', 'object_type', 'object', 'name', 'status', 'created', 'started', 'completed', 'user',
        )
