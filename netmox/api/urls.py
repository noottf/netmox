from netbox.api.routers import NetBoxRouter
from netmox.api import views

app_name = 'netmox'

router = NetBoxRouter()
router.register('proxmox-connections', views.ProxmoxConnectionViewSet)
router.register('proxmox-virtual-machine-references', views.ProxmoxVirtualMachineReferenceViewSet)
router.register('netmox-object-changes', views.NetmoxObjectChangeViewSet)

urlpatterns = router.urls
