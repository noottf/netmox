from netbox.api.routers import NetBoxRouter
from netmox.api import views

app_name = 'netmox'

router = NetBoxRouter()
router.register('proxmox-connections', views.ProxmoxConnectionViewSet)
router.register('lxc-references', views.LxcReferenceViewSet)
router.register('qemu-references', views.QemuReferenceViewSet)
router.register('netmox-object-changes', views.NetmoxObjectChangeViewSet)

urlpatterns = router.urls
