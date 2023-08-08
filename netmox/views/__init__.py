from requests.exceptions import RequestException

from utilities.views import ViewTab, register_model_view
from netbox.views import generic

from netmox.forms import ProxmoxConnectionForm, LxcReferenceForm, QemuReferenceForm
from netmox.models import LxcReference, ProxmoxConnection, NetmoxObjectChange, QemuReference
from netmox.tables import ProxmoxConnectionTable, NetmoxObjectChangeTable
from netmox.proxmox_api import version
from netmox.synchronization.nodes import compare_node_lists


# ProxmoxConnection

class ProxmoxConnectionView(generic.ObjectView):
    queryset = ProxmoxConnection.objects.all()
    template_name = 'netmox/proxmoxconnection.html'

    def get_extra_context(self, request, instance):
        error_text = None
        version_info = None
        try:
            version_info = version.get_version(instance)
        except RequestException as error:
            error_text = f"Failed to connect to Proxmox. ({str(error)})"
        return {
            "error_text": error_text,
            "version_info": version_info,
        }


class ProxmoxConnectionListView(generic.ObjectListView):
    queryset = ProxmoxConnection.objects.all()
    table = ProxmoxConnectionTable


class ProxmoxConnectionEditView(generic.ObjectEditView):
    queryset = ProxmoxConnection.objects.all()
    form = ProxmoxConnectionForm


class ProxmoxConnectionDeleteView(generic.ObjectDeleteView):
    queryset = ProxmoxConnection.objects.all()


@register_model_view(ProxmoxConnection, name='comparison', path='comparison')
class ProxmoxClusterComparisonView(generic.ObjectView):
    queryset = ProxmoxConnection.objects.all()
    template_name = 'netmox/proxmoxconnection_comparison.html'
    tab = ViewTab(
        label="Comparison",
    )

    def get_extra_context(self, request, instance: ProxmoxConnection):
        node_comparison_list = compare_node_lists(instance)

        return {
            "node_comparison_list": node_comparison_list,
        }


class LxcReferenceEditView(generic.ObjectEditView):
    queryset = LxcReference.objects.all()
    form = LxcReferenceForm


class LxcReferenceDeleteView(generic.ObjectDeleteView):
    queryset = LxcReference.objects.all()


class QemuReferenceEditView(generic.ObjectEditView):
    queryset = QemuReference.objects.all()
    form = QemuReferenceForm


class QemuReferenceDeleteView(generic.ObjectDeleteView):
    queryset = QemuReference.objects.all()


class NetmoxObjectChangeListView(generic.ObjectListView):
    queryset = NetmoxObjectChange.objects.all()
    table = NetmoxObjectChangeTable
