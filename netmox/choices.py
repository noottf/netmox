from utilities.choices import ChoiceSet, ColorChoices


def get_badge_color(choice_set, choice):
    if choice is None or choice_set is None:
        return None
    for choice_tuple in choice_set.CHOICES:
        if choice_tuple[0] == choice:
            return choice_tuple[2]
    return ColorChoices.COLOR_GREY


def get_badge_display(choice_set, choice):
    if choice is None or choice_set is None:
        return None
    for choice_tuple in choice_set.CHOICES:
        if choice_tuple[0] == choice:
            return choice_tuple[1]
    return choice.capitalize()


class ProxmoxVirtualMachineTypeChoices(ChoiceSet):
    TYPE_QEMU = 'qemu'
    TYPE_LXC = 'lxc'

    CHOICES = [
        (TYPE_QEMU, 'qemu', 'green'),
        (TYPE_LXC, 'lxc', 'cyan'),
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
