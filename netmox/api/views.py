from netbox.api.viewsets import NetBoxModelViewSet

from netmox import models
from netmox.api import serializers


class ProxmoxConnectionViewSet(NetBoxModelViewSet):
    queryset = models.ProxmoxConnection.objects.prefetch_related('tags', 'cluster')
    serializer_class = serializers.ProxmoxConnectionSerializer


class ProxmoxVirtualMachineReferenceViewSet(NetBoxModelViewSet):
    queryset = models.ProxmoxVirtualMachineReference.objects.prefetch_related('tags', 'netbox_vm')
    serializer_class = serializers.ProxmoxVirtualMachineReferenceSerializer


class NetmoxObjectChangeViewSet(NetBoxModelViewSet):
    queryset = models.NetmoxObjectChange.objects.prefetch_related('tags', 'cluster')
    serializer_class = serializers.NetmoxObjectChangeSerializer


