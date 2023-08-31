from django.contrib.contenttypes.models import ContentType
from django.contrib import messages
from django.shortcuts import render, redirect
from django.views import View
from requests import RequestException

from utilities.rqworker import get_workers_for_queue
from utilities.views import register_model_view, ViewTab
from core.models import Job

from netbox.views import generic
from netmox.forms import ProxmoxConnectionForm, NetmoxJobForm
from netmox.jobs import enqueue
from netmox.models import ProxmoxConnection
from netmox.proxmox_api import version
from netmox.synchronization.nodes import compare_node_lists
from netmox.tables import ProxmoxConnectionTable, NetmoxJobTable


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


"""
@register_model_view(ProxmoxConnection, name='job', path='job')
class ProxmoxConnectionJobListView(generic.ObjectView):
    queryset = ProxmoxConnection.objects.all()
    template_name = 'netmox/proxmoxconnection_jobs.html'
    tab = ViewTab(
        label="Jobs",
    )

    def get_extra_context(self, request, instance: ProxmoxConnection):
        object_type = ContentType.objects.get(app_label='netmox', model='proxmoxconnection')
        jobs = Job.objects.filter(
            object_type=object_type,
            object_id=instance.pk,
        )
        return {
            "jobs": jobs,
        }
"""


@register_model_view(ProxmoxConnection, name='job_list', path='job_list')
class ProxmoxConnectionJobListView(generic.ObjectChildrenView):
    queryset = ProxmoxConnection.objects.all()
    child_model = Job
    table = NetmoxJobTable
    template_name = 'netmox/proxmoxconnection_jobs.html'
    tab = ViewTab(
        label="Jobs",
    )

    def get_children(self, request, parent):
        object_type = ContentType.objects.get(app_label='netmox', model='proxmoxconnection')
        jobs = Job.objects.filter(
            object_type=object_type,
            object_id=parent.pk,
        )
        return jobs


class ProxmoxConnectionJobEditView(View):
    def get(self, request, pk):
        connection = ProxmoxConnection.objects.get(pk=pk)
        form = NetmoxJobForm()

        return render(request, 'netmox/proxmoxconnection_job.html', {
            'connection': connection,
            'form': form,
        })

    def post(self, request, pk):
        connection = ProxmoxConnection.objects.get(pk=pk)
        form = NetmoxJobForm(request.POST)

        # Allow execution only if RQ worker process is running
        if not get_workers_for_queue('default'):
            messages.error(request, "Unable to run script: RQ worker process not running.")

        elif form.is_valid():
            schedule_at = form.cleaned_data.pop("schedule_at")
            interval = form.cleaned_data.pop("interval")
            _ = form.cleaned_data.pop("tags")  # todo, don't include tags in form data
            config = form.cleaned_data
            enqueue(connection, request, config, schedule_at, interval)

            return redirect('plugins:netmox:proxmoxconnection_job_list', pk=connection.pk)

        return render(request, 'netmox/proxmoxconnection_job.html', {
            'connection': connection,
            'form': form,
        })
