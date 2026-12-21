from extras.plugins import PluginConfig


class NetMoxConfig(PluginConfig):
    name = 'netmox'
    verbose_name = 'Netmox'
    description = 'Synchronise virtualization documentation with Proxmox VE.'
    min_version = "3.5"
    version = '0.1.0'
    author = 'Thorsten Elias Rausch'
    author_email = 'thorsten-elias-rausch@protonmail.com'
    base_url = 'netmox'


config = NetMoxConfig
