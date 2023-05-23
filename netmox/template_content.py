from extras.plugins import PluginTemplateExtension


class VirtualMachineExtension(PluginTemplateExtension):
    """
    Extends the Virtual Machine page to show a reference to a VM on a Proxmox cluster.
    """
    model = 'virtualization.virtualmachine'

    def left_page(self):
        # print(self.context['object'].proxmoxvirtualmachinereference)
        return self.render('netmox/extend_virtualmachine.html')


class ClusterExtension(PluginTemplateExtension):
    """
    Extends the Cluster page to show a connection to a Proxmox cluster.
    """
    model = 'virtualization.cluster'

    def left_page(self):
        return self.render('netmox/extend_cluster.html')


# PluginTemplateExtension subclasses must be packaged into an iterable named
# template_extensions to be imported by NetBox.
template_extensions = [VirtualMachineExtension, ClusterExtension]