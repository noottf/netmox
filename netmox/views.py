from netbox.views import generic
from . import models, tables, forms


class ProxmoxConnectionListView(generic.ObjectListView):
    queryset = models.ProxmoxConnection.objects.all()
    table = tables.ProxmoxConnectionTable


class ProxmoxConnectionEditView(generic.ObjectEditView):
    queryset = models.ProxmoxConnection.objects.all()
    form = forms.ProxmoxConnectionForm
