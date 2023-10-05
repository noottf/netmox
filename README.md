# Netmox

A plugin for NetBox to synchronise virtualization documentation with Proxmox VE.

## Features

Clusters, nodes and virtual machines can be synchronized with one or multiple Proxmox VE clusters using the Proxmox VE
API by creating and using Proxmox Connections on NetBox.

Nodes are represented by Devices assigned to a cluster. QEMU virtual machines and LXC containers can be represented
using NetBox's virtual machines by added a QEMU or LXC reference to the virtual machine in its details page.

Discrepancies can be found and corrected on either NetBox or Proxmox VE by using the Proxmox Connection's "Comparison"
page. Alternatively, background jobs can be used to automatically make such changes.

## Dependencies

The plugin is developed for

- [NetBox version 4.3.2.](https://docs.netbox.dev/en/stable/installation/)
- [Proxmox VE version 7.4](https://www.proxmox.com/en/proxmox-virtual-environment/overview)

## Installation for Production

### 1. Clone the plugin

Download or clone the plugin into a dicectory which NetBox can access.

```sh
cd /opt/
git clone https://gitlab.itd-services.de/th8ra6/netmox.git netmox # Replace with wherever this may be hosted in the future.
```

### 2. Setup the plugin

Run the plugin's setup script within NetBox's virtual environment.

```sh
source /opt/netbox/venv/bin/activate
python /opt/netmox/setup.py install
```

### 3. Enable the plugin

Enable the plugin in NetBox's configuration file at `/opt/netbox/netbox/netbox/configuration.py`.

```sh
edit /opt/netbox/netbox/netbox/configuration.py
```

Locate or create the variable `PLUGINS` and add `netmox` to the list.

```py
PLUGINS = [
    "example_plugin1",
    "example_plugin2",
    "netmox"
]
```

### 4. Migrate the databse

Migrate NetBox's database to include Netmox's models.

```
python /opt/netbox/netbox/manage.py migrate
```

### 5. Restart NetBox

Restart NetBox's services to load the plugin.

```sh
sudo systemctl restart netbox netbox-rq
```

## Installation for Development

### 1. Clone the plugin

Download or clone the plugin into a dicectory which NetBox can access.

```sh
cd /opt/
git clone https://gitlab.itd-services.de/th8ra6/netmox.git netmox # Replace with wherever this may be hosted in the future.
```

### 2. Create a virtual environment

Create a virtual environment for ccontrol over the installed versions of dependencies.

```sh
python-m venv ~/.virtualenvs/netmox
```

In order to make NetBox's python packages available within this environment, create a path file pointing to it.

```sh
echo /opt/netbox/netbox > ~/.virtualenvs/netmox/lib/python3.8/site-packages/netbox.pth
```

### 3. Setup the plugin

Run the plugin's setup script within NetBox's virtual environment.

```sh
source /opt/netbox/venv/bin/activate
python /opt/netmox/setup.py develop
```

### 4. Enable the plugin

Enable the plugin in NetBox's configuration file at `/opt/netbox/netbox/netbox/configuration.py`.

```sh
edit /opt/netbox/netbox/netbox/configuration.py
```

Locate or create the variable `PLUGINS` and add `netmox` to the list.

```py
PLUGINS = [
    "example_plugin1",
    "example_plugin2",
    "netmox"
]
```

### 5. Migrate the databse

Migrate NetBox's PostgresQL database to include Netmox's models.

```
python /opt/netbox/netbox/manage.py migrate
```

These migrations are performed using migration scripts, which are located in `netmox/netmox/migrations`. These files are
gererated by with Django based on the models defined in `netmox/netmox/models.py`. If you add, edit or remove these
models, new migration scripts need to be generated and applied.

```
python /opt/netbox/netbox/manage.py makemigrations netmox
python /opt/netbox/netbox/manage.py migrate
```

Do not manually edit or delete the migration files, as these are also required for undoing database migrations.

### 6. Restart NetBox

In order to use test the plugin, you may either restart NetBox's services ...

```sh
sudo systemctl restart netbox netbox-rq
```

... or run NetBox on its own.

```
python /opt/netbox/netbox/manage.py runserver 0.0.0.0:8001
```

However, in order to use the background jobs for automated synchronization, NetBox's netbox-rq service is required to be
running.

---
More information about developing plugins can be found [here](https://docs.netbox.dev/en/stable/plugins/development/).
