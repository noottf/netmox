from extras.plugins import PluginMenuItem

menu_items = (
    PluginMenuItem(
        link='plugins:netmox:proxmoxconnection_list',
        link_text='Connections',
    ),
    PluginMenuItem(
        link='plugins:netmox:proxmoxconnection_add',
        link_text='Discrepancies',
    ),
    PluginMenuItem(
        link='plugins:netmox:proxmoxconnection_add',
        link_text='Changelog',
    ),
)
