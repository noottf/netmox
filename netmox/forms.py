from django import forms

from core.models import Job
from extras.choices import DurationChoices
from netbox.forms import NetBoxModelForm
from netmox.choices import SynchronizationActionChoices
from utilities.forms import BootstrapMixin
from utilities.forms.fields import DynamicModelChoiceField
from utilities.forms.widgets import DateTimePicker, NumberWithOptions
from utilities.utils import local_now

from netmox.models import QemuReference, LxcReference, ProxmoxConnection


class ProxmoxConnectionForm(NetBoxModelForm):
    class Meta:
        model = ProxmoxConnection
        fields = ('name', 'cluster', 'host', 'user', 'realm', 'token_name', 'token_value', 'verify_ssl', 'device_type',
                  'device_role', 'tags')


class LxcReferenceForm(NetBoxModelForm):
    class Meta:
        model = LxcReference
        fields = ('netbox_vm', 'proxmox_vmid', 'swap')


class QemuReferenceForm(NetBoxModelForm):
    class Meta:
        model = QemuReference
        fields = ('netbox_vm', 'proxmox_vmid')


class NetmoxJobForm(NetBoxModelForm):
    schedule_at = forms.DateTimeField(
        required=False,
        widget=DateTimePicker(),
        label="Schedule at",
        help_text="Schedule execution of script to a set time",
    )
    interval = forms.IntegerField(
        required=False,
        min_value=1,
        label="Recurs every",
        widget=NumberWithOptions(
            options=DurationChoices
        ),
        help_text="Interval at which this script is re-run (in minutes)"
    )

    on_node_proxmox_only = forms.ChoiceField(
        choices=SynchronizationActionChoices.as_django_choices(),
        label="If Proxmox VE only",
        required=True,
        initial=SynchronizationActionChoices.ACTION_NONE,
    )
    on_node_netbox_only = forms.ChoiceField(
        choices=SynchronizationActionChoices.as_django_choices(),
        label="If NetBox only",
        required=True,
        initial=SynchronizationActionChoices.ACTION_NONE,
    )
    on_node_mismatch = forms.ChoiceField(
        choices=SynchronizationActionChoices.as_django_choices(),
        label="Mismatching properties",
        required=True,
        initial=SynchronizationActionChoices.ACTION_NONE,
    )

    on_lxc_proxmox_only = forms.ChoiceField(
        choices=SynchronizationActionChoices.as_django_choices(),
        label="If Proxmox VE only",
        required=True,
        initial=SynchronizationActionChoices.ACTION_NONE,
    )
    on_lxc_netbox_only = forms.ChoiceField(
        choices=SynchronizationActionChoices.as_django_choices(),
        label="If NetBox only",
        required=True,
        initial=SynchronizationActionChoices.ACTION_NONE,
    )
    on_lxc_mismatch = forms.ChoiceField(
        choices=SynchronizationActionChoices.as_django_choices(),
        label="Mismatching properties",
        required=True,
        initial=SynchronizationActionChoices.ACTION_NONE,
    )

    on_qemu_proxmox_only = forms.ChoiceField(
        choices=SynchronizationActionChoices.as_django_choices(),
        label="If Proxmox VE only",
        required=True,
        initial=SynchronizationActionChoices.ACTION_NONE,
    )
    on_qemu_netbox_only = forms.ChoiceField(
        choices=SynchronizationActionChoices.as_django_choices(),
        label="If NetBox only",
        required=True,
        initial=SynchronizationActionChoices.ACTION_NONE,
    )
    on_qemu_mismatch = forms.ChoiceField(
        choices=SynchronizationActionChoices.as_django_choices(),
        label="Mismatching properties",
        required=True,
        initial=SynchronizationActionChoices.ACTION_NONE,
    )

    fieldsets = (
        ('Job', ('connection', 'schedule_at', 'interval')),
        ('Nodes', ('on_node_netbox_only', 'on_node_proxmox_only', 'on_node_mismatch')),
        ('LXC containers', ('on_lxc_netbox_only', 'on_lxc_proxmox_only', 'on_lxc_mismatch')),
        ('QEMU virtual machines', ('on_qemu_netbox_only', 'on_qemu_proxmox_only', 'on_qemu_mismatch')),
    )

    def __init__(self, *args, scheduling_enabled=True, **kwargs):
        super().__init__(*args, **kwargs)

        # Annotate the current system time for reference
        now = local_now().strftime('%Y-%m-%d %H:%M:%S')
        self.fields['schedule_at'].help_text += f' (current time: <strong>{now}</strong>)'

        # Remove scheduling fields if scheduling is disabled
        if not scheduling_enabled:
            self.fields.pop('schedule_at')
            self.fields.pop('interval')

    def clean(self):
        scheduled_time = self.cleaned_data.get('schedule_at')
        if scheduled_time and scheduled_time < local_now():
            raise forms.ValidationError('Scheduled time must be in the future.')

        # When interval is used without schedule at, schedule for the current time
        if self.cleaned_data.get('interval') and not scheduled_time:
            self.cleaned_data['schedule_at'] = local_now()

        return self.cleaned_data

    class Meta:
        model = Job
        fields = (
            'schedule_at', 'interval',
            'on_node_netbox_only', 'on_node_proxmox_only', 'on_node_mismatch',
            'on_lxc_netbox_only', 'on_lxc_proxmox_only', 'on_lxc_mismatch',
            'on_qemu_netbox_only', 'on_qemu_proxmox_only', 'on_qemu_mismatch',
        )
