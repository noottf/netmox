from django.http import JsonResponse
from django.views import View
from netbox.views import generic

from . import models, tables, forms

from .proxmox.api.nodes import get_nodes


class ProxmoxConnectionView(generic.ObjectView):
    queryset = models.ProxmoxConnection.objects.all()


class ProxmoxConnectionListView(generic.ObjectListView):
    queryset = models.ProxmoxConnection.objects.all()
    table = tables.ProxmoxConnectionTable


class ProxmoxConnectionEditView(generic.ObjectEditView):
    queryset = models.ProxmoxConnection.objects.all()
    form = forms.ProxmoxConnectionForm


class ProxmoxConnectionDeleteView(generic.ObjectDeleteView):
    queryset = models.ProxmoxConnection.objects.all()


class ComparisonView(View):
    def get(self, request):
        conn = models.ProxmoxConnection.objects.all().first()
        nodes = get_nodes(conn)
        return JsonResponse({'data': nodes})
