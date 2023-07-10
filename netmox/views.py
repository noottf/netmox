from requests.exceptions import RequestException
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from dcim.models import Device
from utilities.views import ViewTab
from virtualization.models import VirtualMachine
from netbox.views import generic

from netmox.forms import ProxmoxConnectionForm, ProxmoxVirtualMachineReferenceForm
from netmox.models import ProxmoxVirtualMachineReference, ProxmoxConnection
from netmox.tables import ProxmoxConnectionTable
from netmox.proxmox_api import version
from netmox.proxmox_api.nodes import get_virtual_machine
from netmox.synchronization.nodes import compare_node_lists, get_node_property_comparer_by_id
from netmox.synchronization.virtualmachines.properties import VirtualMachinePropertyComparer
from netmox.synchronization.nodes.properties import NodePropertyComparer
from netmox.synchronization.virtualmachines import vm_property_comparers, get_vm_property_comparer_by_id, \
    VirtualMachineComparison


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


# Comparison

class ProxmoxClusterComparisonView(generic.ObjectView):
    queryset = ProxmoxConnection.objects.all()
    template_name = 'netmox/comparison.html'
    tab = ViewTab("Comparison")

    def get_extra_context(self, request, instance: ProxmoxConnection):
        node_comparison_list = compare_node_lists(instance)

        return {
            "node_comparison_list": node_comparison_list,
        }


@require_GET
def node_comparison_display_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_create_netbox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_create_proxmox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_bulk_update_netbox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_bulk_update_proxmox_view(request, connection_pk: int, node_name: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_update_netbox_view(request, connection_pk: int, node_name: str, key: str, value: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    comparer: NodePropertyComparer = get_node_property_comparer_by_id(key)
    comparer.update_netbox(connection, node_name, value)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_POST
def node_comparison_update_proxmox_view(request, connection_pk: int, node_name: str, key: str, value: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    comparer: NodePropertyComparer = get_node_property_comparer_by_id(key)
    comparer.update_proxmox(connection, node_name, value)
    context = {}  # todo
    return render(request, 'netmox/inc/node_comparison.html', context)


@require_GET
def vm_comparison_display_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    return render_vm_comparison(request, connection, node_name, vmid)


@require_POST
def vm_comparison_create_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    device = Device.objects.get(name=node_name)
    vm = VirtualMachine(device=device, cluster=device.cluster, site=device.site)
    vm.save()
    ref = ProxmoxVirtualMachineReference(netbox_vm=vm, proxmox_vmid=vmid)
    ref.save()

    for comparer in vm_property_comparers:
        value = comparer.get_proxmox_value(connection, node_name, vmid)
        comparer.update_netbox_value(connection, node_name, vmid, value)

    return render_vm_comparison(request, connection, node_name, vmid)


@require_POST
def vm_comparison_create_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo

    return render_vm_comparison(request, connection, node_name, vmid)


@require_POST
def vm_comparison_bulk_update_netbox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)

    for comparer in vm_property_comparers:
        value = comparer.get_proxmox_value(connection, node_name, vmid)
        comparer.update_netbox_value(connection, node_name, vmid, value)

    return render_vm_comparison(request, connection, node_name, vmid)


@require_POST
def vm_comparison_bulk_update_proxmox_view(request, connection_pk: int, node_name: str, vmid: int):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    context = {}  # todo

    return render_vm_comparison(request, connection, node_name, vmid)


@require_POST
def vm_comparison_update_netbox_view(request, connection_pk: int, node_name: str, vmid: int, key: str, value: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    comparer: VirtualMachinePropertyComparer = get_vm_property_comparer_by_id(key)
    comparer.update_netbox_value(connection, node_name, vmid, value)

    return render_vm_comparison(request, connection, node_name, vmid)


@require_POST
def vm_comparison_update_proxmox_view(request, connection_pk: int, node_name: str, vmid: int, key: str, value: str):
    connection: ProxmoxConnection = ProxmoxConnection.objects.get(pk=connection_pk)
    comparer: VirtualMachinePropertyComparer = get_vm_property_comparer_by_id(key)
    comparer.update_proxmox_value(connection, node_name, vmid, value)
    context = {}  # todo

    return render_vm_comparison(request, connection, node_name, vmid)


def render_vm_comparison(request, connection, node_name, vmid):
    netbox_vm = ProxmoxVirtualMachineReference.from_node_name_and_vmid(node_name, vmid).netbox_vm
    proxmox_vm = get_virtual_machine(connection, node_name, vmid)
    vm_comparison = VirtualMachineComparison(vmid, netbox_vm, proxmox_vm)

    context = {
        "connection_pk": connection.pk,
        "node_name": node_name,
        "vm_comparison": vm_comparison,
        "collapsed": False,
    }

    return render(request, 'netmox/inc/vm_comparison.html', context)


# ProxmoxVirtualMachineReference

class ProxmoxVirtualMachineReferenceEditView(generic.ObjectEditView):
    queryset = ProxmoxVirtualMachineReference.objects.all()
    form = ProxmoxVirtualMachineReferenceForm


class ProxmoxVirtualMachineReferenceDeleteView(generic.ObjectDeleteView):
    queryset = ProxmoxVirtualMachineReference.objects.all()
