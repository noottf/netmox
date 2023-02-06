from netbox.api.routers import NetBoxRouter
from . import views

app_name = 'netmox'

router = NetBoxRouter()
router.register('connections', views.ProxmoxConnectionViewSet)

urlpatterns = router.urls
