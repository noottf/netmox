from netbox.views import generic

from netmox.forms import LxcReferenceForm, QemuReferenceForm
from netmox.models import LxcReference, NetmoxObjectChange, QemuReference
from netmox.tables import NetmoxObjectChangeTable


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


class NetmoxObjectChangeView(generic.ObjectView):
    queryset = NetmoxObjectChange.objects.all()
    template_name = 'netmox/netmoxobjectchange.html'
