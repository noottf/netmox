from netbox.api.routers import NetBoxRouter
from netmox.api import views

app_name = 'netmox'

router = NetBoxRouter()
router.register('proxmox-connections', views.ProxmoxConnectionViewSet)
router.register('proxmox-virtual-machine-references', views.ProxmoxVirtualMachineReferenceViewSet)

urlpatterns = router.urls
