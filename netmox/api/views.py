from netbox.api.viewsets import NetBoxModelViewSet

from .. import models
from . import serializers


class ProxmoxConnectionViewSet(NetBoxModelViewSet):
    queryset = models.ProxmoxConnection.objects.prefetch_related('tags', 'cluster')
    serializer_class = serializers.ProxmoxConnectionSerializer

