from dataclasses import dataclass

from utilities.choices import ChoiceSet, ColorChoices


def get_badge_info(choice_set, choice):
    if choice_set is None or choice is None:
        return None
    for choice_tuple in choice_set.CHOICES:
        if choice_tuple[0] == choice:
            return ChoiceBadgeInfo(
                choice=choice,
                display=choice_tuple[1],
                color=choice_tuple[2]
            )
    return ChoiceBadgeInfo(
        choice=choice,
        display=choice.capitalize(),
        color=ColorChoices.COLOR_GREY
    )


@dataclass
class ChoiceBadgeInfo:
    choice: str
    display: str
    color: str

    def __json__(self):
        return self.__dict__


class ProxmoxVirtualMachineStatusChoices(ChoiceSet):
    STATUS_RUNNING = 'running'
    STATUS_STOPPED = 'stopped'

    CHOICES = [
        (STATUS_RUNNING, 'Running', 'green'),
        (STATUS_STOPPED, 'Stopped', 'gray'),
    ]


class ProxmoxNodeStatusChoices(ChoiceSet):
    STATUS_ONLINE = 'online'
    STATUS_OFFLINE = 'offline'
    STATUS_UNKNOWN = 'unknown'

    CHOICES = [
        (STATUS_ONLINE, 'Online', 'green'),
        (STATUS_OFFLINE, 'Offline', 'gray'),
        (STATUS_UNKNOWN, 'Unknown', 'yellow'),
    ]


class ComparisonIssueChoices(ChoiceSet):
    ISSUE_NONE = "none"
    ISSUE_MISMATCH = "mismatch"
    ISSUE_PROXMOX_MISSING = "proxmox_missing"
    ISSUE_NETBOX_MISSING = "netbox_missing"

    CHOICES = [
        (ISSUE_NONE, 'No Issue', 'green'),
        (ISSUE_MISMATCH, 'Mismatch', 'orange'),
        (ISSUE_PROXMOX_MISSING, 'Missing on Proxmox', 'red'),
        (ISSUE_NETBOX_MISSING, 'Missing on NetBox', 'red'),
    ]


class SynchronizationActionChoices(ChoiceSet):
    ACTION_NONE = "none"
    ACTION_UPDATE_NETBOX = "netbox"
    ACTION_UPDATE_PROXMOX = "proxmox"

    CHOICES = (
        (ACTION_NONE, 'No action', "gray"),
        (ACTION_UPDATE_NETBOX, 'Update NetBox', "blue"),
        (ACTION_UPDATE_PROXMOX, 'Update Proxmox', "yellow"),
    )

    @classmethod
    def as_django_choices(cls):
        return ((a, b) for (a, b, _) in cls.CHOICES)


class NetmoxObjectChangeTypeChoices(ChoiceSet):
    TYPE_QEMU = 'qemu'
    TYPE_LXC = 'lxc'
    TYPE_NODE = 'node'

    CHOICES = [
        (TYPE_QEMU, 'QEMU', 'white'),
        (TYPE_LXC, 'LXC', 'yellow'),
        (TYPE_NODE, 'Node', 'orange'),
    ]


class NetmoxObjectChangeActionChoices(ChoiceSet):
    ACTION_CREATE = 'create'
    ACTION_UPDATE = 'update'
    ACTION_DELETE = 'delete'

    CHOICES = (
        (ACTION_CREATE, 'Created', "green"),
        (ACTION_UPDATE, 'Updated', "blue"),
        (ACTION_DELETE, 'Deleted', "red"),
    )


class NetmoxObjectChangePlatformChoices(ChoiceSet):
    PLATFORM_NETBOX = 'netbox'
    PLATFORM_PROXMOX = 'proxmox'

    CHOICES = (
        (PLATFORM_NETBOX, 'NetBox', "blue"),
        (PLATFORM_PROXMOX, 'Proxmox', "yellow"),
    )
