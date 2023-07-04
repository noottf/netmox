from extras.plugins import PluginConfig


class NetMoxConfig(PluginConfig):
    name = 'netmox'
    verbose_name = 'NetMox'
    description = 'Synchronise virtualization documentation with Proxmox VE.'
    version = '0.1.0'
    author = 'Thorsten Elias Rausch'
    author_email = 'thorsten.rausch@it-designers.de'
    base_url = 'netmox'


config = NetMoxConfig
