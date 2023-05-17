from utilities.choices import ChoiceSet


class ProxmoxVirtualMachineTypeChoices(ChoiceSet):
    TYPE_QEMU = 'qemu'
    TYPE_LXC = 'lxc'

    CHOICES = [
        (TYPE_QEMU, 'qemu', 'green'),
        (TYPE_LXC, 'lxc', 'cyan'),
    ]