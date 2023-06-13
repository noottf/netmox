from utilities.choices import ChoiceSet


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
