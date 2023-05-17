from extras.plugins import PluginTemplateExtension

from netmox.models import ProxmoxVirtualMachineReference


class VirtualMachineExtension(PluginTemplateExtension):
    """
    Extends the Virtual Machines page to show a reference to a VM on a Proxmox cluster.
    """
    model = 'virtualization.virtualmachine'

    def left_page(self):
       # print(self.context['object'].proxmoxvirtualmachinereference)
        return self.render('netmox/extend_virtualmachine.html')


# PluginTemplateExtension subclasses must be packaged into an iterable named
# template_extensions to be imported by NetBox.
template_extensions = [VirtualMachineExtension]