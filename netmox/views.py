from netbox.views import generic
from utilities.views import ViewTab

from netmox import models, forms, tables
from netmox.proxmox import version
from netmox.comparison.nodes import compare_node_lists
from netmox.comparison.virtualmachines import compare_vm_lists


# ProxmoxConnection

class ProxmoxConnectionView(generic.ObjectView):
    queryset = models.ProxmoxConnection.objects.all()
    template_name = 'netmox/proxmoxconnection.html'

    def get_extra_context(self, request, instance):
        version_info = version.get_version(instance)
        return {
            "proxmox_version": version_info.version,
            "proxmox_release": version_info.release,
            "proxmox_repoid": version_info.repoid,
        }


class ProxmoxConnectionListView(generic.ObjectListView):
    queryset = models.ProxmoxConnection.objects.all()
    table = tables.ProxmoxConnectionTable


class ProxmoxConnectionEditView(generic.ObjectEditView):
    queryset = models.ProxmoxConnection.objects.all()
    form = forms.ProxmoxConnectionForm


class ProxmoxConnectionDeleteView(generic.ObjectDeleteView):
    queryset = models.ProxmoxConnection.objects.all()


# Comparison

class ProxmoxClusterComparisonView(generic.ObjectView):
    queryset = models.ProxmoxConnection.objects.all()
    template_name = 'netmox/comparison.html'
    tab = ViewTab("Comparison")

    def get_extra_context(self, request, instance: models.ProxmoxConnection):
        node_comparison_list = compare_node_lists(instance)
        vm_comparison_list = compare_vm_lists(instance)

        return {
            "node_comparison_list": node_comparison_list,
            "vm_comparison_list": vm_comparison_list,
        }


# ProxmoxVirtualMachineReference

class ProxmoxVirtualMachineReferenceEditView(generic.ObjectEditView):
    queryset = models.ProxmoxVirtualMachineReference.objects.all()
    form = forms.ProxmoxVirtualMachineReferenceForm


class ProxmoxVirtualMachineReferenceDeleteView(generic.ObjectDeleteView):
    queryset = models.ProxmoxVirtualMachineReference.objects.all()
