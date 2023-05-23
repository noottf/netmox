from dcim.models import Device
from virtualization.models import VirtualMachine
from netbox.views import generic
from utilities.views import ViewTab

from netmox import models, forms, tables
from netmox.comparison import NodeComparison, NodeInfo, Issue, VirtualMachineComparison, VirtualMachineInfo
from netmox.proxmox import version, nodes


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
        proxmox_nodes = [{
            "name": proxmox_node.node,
            "status": proxmox_node.status,
            "virtual_machines": len(nodes.get_virtual_machines(instance, proxmox_node.node)),
        } for proxmox_node in nodes.get_nodes(instance)]

        netbox_devices = [{
            "name": netbox_device.name,
            "status": netbox_device.status,
            "virtual_machines": VirtualMachine.objects.filter(cluster=instance.cluster, device=netbox_device.id).count()
        } for netbox_device in list(Device.objects.filter(cluster=instance.cluster))]

        comparison = [
            NodeComparison(
                netbox_variant=NodeInfo(name="shw-0025", status="active"),
                proxmox_variant=NodeInfo(name="shw-0025", status="online"),
                issue=Issue.NONE,
                virtual_machines=[
                    VirtualMachineComparison(
                        netbox_variant=VirtualMachineInfo(name="vm1", status=""),
                        proxmox_variant=VirtualMachineInfo(name="ubuntu2004-templ", status=""),
                        issue=Issue.MISMATCH
                    )
                ]
            )
        ]

        return {
            "proxmox_nodes": proxmox_nodes,
            "netbox_devices": netbox_devices,
            "comparison": comparison
        }


# ProxmoxVirtualMachineReference

class ProxmoxVirtualMachineReferenceEditView(generic.ObjectEditView):
    queryset = models.ProxmoxVirtualMachineReference.objects.all()
    form = forms.ProxmoxVirtualMachineReferenceForm


class ProxmoxVirtualMachineReferenceDeleteView(generic.ObjectDeleteView):
    queryset = models.ProxmoxVirtualMachineReference.objects.all()
