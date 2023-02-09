from extras.plugins import PluginMenuButton, PluginMenuItem
from utilities.choices import ButtonColorChoices

menu_items = (
    PluginMenuItem(
        link='plugins:netmox:proxmoxconnection_list',
        link_text='Connections',
        buttons=[
            PluginMenuButton(
                link='plugins:netmox:proxmoxconnection_add',
                title='Add',
                icon_class='mdi mdi-plus-thick',
                color=ButtonColorChoices.GREEN
            )
        ]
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
