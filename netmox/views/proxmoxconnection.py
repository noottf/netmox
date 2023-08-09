from django.views.decorators.http import require_POST
from requests import RequestException

from core.models import Job
from netbox.views import generic
from netmox.forms import ProxmoxConnectionForm
from netmox.models import ProxmoxConnection
from netmox.proxmox_api import version
from netmox.synchronization.nodes import compare_node_lists
from netmox.tables import ProxmoxConnectionTable
from utilities.views import register_model_view, ViewTab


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
class ProxmoxConnectionComparisonView(generic.ObjectView):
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


@register_model_view(ProxmoxConnection, name='jobs', path='jobs')
class ProxmoxConnectionJobsView(generic.ObjectView):
    queryset = ProxmoxConnection.objects.all()
    template_name = 'netmox/proxmoxconnection_jobs.html'
    tab = ViewTab(
        label="Jobs",
    )

    def get_extra_context(self, request, instance: ProxmoxConnection):
        return {}


def dummy():
    print("test2")


# @require_POST
def proxmoxconnection_create_job_view(request, connection_pk: int):
    print("test")
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    job = Job.enqueue(
        func=dummy,
        instance=connection,
        name="Netmox Synchronization",
        user=request.user,
        schedule_at=None,
        interval=None,

        # run_script,
        #
        # data=form.cleaned_data,
        # request=copy_safe_request(request),
        # job_timeout=script.job_timeout,
        # commit=form.cleaned_data.pop('_commit')
    )
