import json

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


class ProxmoxVirtualMachineTypeChoices(ChoiceSet):
    TYPE_QEMU = 'qemu'
    TYPE_LXC = 'lxc'

    CHOICES = [
        (TYPE_QEMU, 'QEMU', 'orange'),
        (TYPE_LXC, 'LXC', 'yellow'),
    ]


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


class Issue(ChoiceSet):
    ISSUE_NONE = "none"
    ISSUE_MISMATCH = "mismatch"
    ISSUE_PROXMOX_MISSING = "proxmox_missing"
    ISSUE_NETBOX_MISSING = "netbox_missing"

    CHOICES = [
        (ISSUE_NONE, 'No Issue', 'green'),
        (ISSUE_MISMATCH, 'Mismatch', 'orange'),
        (ISSUE_PROXMOX_MISSING, 'Missing on Proxmox', 'red'),
        (ISSUE_NETBOX_MISSING, 'Missing on Netbox', 'red'),
    ]


class NetmoxObjectChangeTypeChoices(ChoiceSet):
    TYPE_VM = 'vm'
    TYPE_NODE = 'node'

    CHOICES = [
        (TYPE_VM, 'VM', 'white'),
        (TYPE_NODE, 'Node', 'white'),
    ]


class NetmoxObjectChangeActionChoices(ChoiceSet):
    ACTION_CREATE_ON_NETBOX = 'create-netbox'
    ACTION_CREATE_ON_PROXMOX = 'create-proxmox'
    ACTION_DELETE_ON_NETBOX = 'delete-netbox'
    ACTION_DELETE_ON_PROXMOX = 'delete-proxmox'
    ACTION_UPDATE_ON_NETBOX = 'update-netbox'
    ACTION_UPDATE_ON_PROXMOX = 'update-proxmox'

    CHOICES = [
        (ACTION_CREATE_ON_NETBOX, "Create on NetBox", "blue"),
        (ACTION_CREATE_ON_PROXMOX, "Create on Proxmox", "blue"),
        (ACTION_DELETE_ON_NETBOX, "Delete on NetBox", "yellow"),
        (ACTION_DELETE_ON_PROXMOX, "Delete on Proxmox", "yellow"),
        (ACTION_UPDATE_ON_NETBOX, "Update on NetBox", "red"),
        (ACTION_UPDATE_ON_PROXMOX, "Update on Proxmox", "red"),
    ]
