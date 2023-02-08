from django.http import JsonResponse
from django.views import View
from netbox.views import generic
from utilities.views import register_model_view, ViewTab

from . import models, tables, forms
from .proxmox.api import nodes, version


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


# @register_model_view(models.ProxmoxConnection, "comparison", "comparison")
class ProxmoxClusterComparison(generic.ObjectView):
    queryset = models.ProxmoxConnection.objects.all()
    template_name = 'netmox/comparison.html'
    tab = ViewTab("Comparison")


class ComparisonView(View):
    def get(self, request):
        conn = models.ProxmoxConnection.objects.all().first()
        proxmox_nodes = nodes.get_nodes(conn)
        return JsonResponse({'data': proxmox_nodes})
