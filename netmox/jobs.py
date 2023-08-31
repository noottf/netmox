import logging
import traceback
from dataclasses import dataclass
from datetime import timedelta

from django.db import transaction
from core.choices import JobStatusChoices
from core.models import Job
from extras.choices import LogLevelChoices
from extras.signals import clear_webhooks
from utilities.exceptions import AbortScript
from utilities.utils import copy_safe_request

from netmox.choices import ComparisonIssueChoices, SynchronizationActionChoices
from netmox.models import ProxmoxConnection
from netmox.synchronization.nodes import compare_node_lists, NodeComparison, get_lxc_vmids_for_node
import netmox.synchronization.nodes.actions as node_actions
from netmox.synchronization.lxc import LxcComparison
import netmox.synchronization.lxc.actions as lxc_actions
from netmox.synchronization.qemu import QemuComparison
import netmox.synchronization.qemu.actions as qemu_actions


@dataclass
class ScriptConfig:
    on_lxc_mismatch: SynchronizationActionChoices
    on_lxc_netbox_only: SynchronizationActionChoices
    on_lxc_proxmox_only: SynchronizationActionChoices
    on_node_mismatch: SynchronizationActionChoices
    on_node_netbox_only: SynchronizationActionChoices
    on_node_proxmox_only: SynchronizationActionChoices
    on_qemu_mismatch: SynchronizationActionChoices
    on_qemu_netbox_only: SynchronizationActionChoices
    on_qemu_proxmox_only: SynchronizationActionChoices


class Script:
    def __init__(self, conn, job, config):
        self.conn = conn
        self.job = job
        self.config = config
        self.log = []

    def log_debug(self, message):
        self.log.append((LogLevelChoices.LOG_DEFAULT, message))

    def log_success(self, message):
        self.log.append((LogLevelChoices.LOG_SUCCESS, message))

    def log_info(self, message):
        self.log.append((LogLevelChoices.LOG_INFO, message))

    def log_warning(self, message):
        self.log.append((LogLevelChoices.LOG_WARNING, message))

    def log_failure(self, message):
        self.log.append((LogLevelChoices.LOG_FAILURE, message))

    def get_data(self):
        return {
            "config": self.config,
            "log": self.log,
        }

    def synchronize(self):
        config = ScriptConfig(**self.config)
        node_comparisons = compare_node_lists(self.conn)

        self.log_info(f"{len(node_comparisons)} nodes found.")
        for node_comparison in node_comparisons:
            node_name = node_comparison.name
            self.log_info(f"Synchronizing node '{node_name}' (issue: {node_comparison.issue})")
            try:
                self.synchronize_node(config, node_comparison, node_name)
            except Exception as e:
                self.log_failure(f"Could not update node '{node_name}' due to exception '{e}'.")
                self.log_failure(traceback.format_exc())
                self.log_warning(f"Skipping LXC and QEMU synchronization for node '{node_name}' due to error.")
                break

            lxc_vmids = node_comparison.lxc_vmids()
            self.log_info(f"{len(lxc_vmids)} LXC containers found on node '{node_name}'.")
            for vmid in lxc_vmids:
                lxc_comparison = LxcComparison(self.conn, node_name, vmid)
                self.log_info(f"Synchronizing LXC '{vmid}' on node '{node_name}' (issue: {lxc_comparison.issue})")
                try:
                    self.synchronize_lxc(config, lxc_comparison, node_name, vmid)
                except Exception as e:
                    self.log_failure(f"Could not update LXC '{vmid}' due to exception '{e}'.")
                    self.log_failure(traceback.format_exc())

            qemu_vmids = node_comparison.qemu_vmids()
            self.log_info(f"{len(qemu_vmids)} QEMU virtual machines on node '{node_name}' found.")
            for vmid in qemu_vmids:
                qemu_comparison = QemuComparison(self.conn, node_name, vmid)
                self.log_info(f"Synchronizing QEMU '{vmid}' on node '{node_name}' (issue: {qemu_comparison.issue})")
                try:
                    self.synchronize_qemu(config, qemu_comparison, node_name, vmid)
                except Exception as e:
                    self.log_failure(f"Could not update QEMU '{vmid}' due to exception '{e}'.")
                    self.log_failure(traceback.format_exc())

        self.log_success("Synchronization complete.")

    def synchronize_node(self, config, node_comparison, node_name):
        if node_comparison.issue == ComparisonIssueChoices.ISSUE_NETBOX_MISSING:
            if config.on_node_proxmox_only == SynchronizationActionChoices.ACTION_UPDATE_NETBOX:
                self.log_info("Creating node on NetBox.")
                node_actions.create_netbox_node(self.job.user, self.conn, node_name)
            else:
                self.log_info("Ignoring issue.")
        elif node_comparison.issue == ComparisonIssueChoices.ISSUE_PROXMOX_MISSING:
            if config.on_node_netbox_only == SynchronizationActionChoices.ACTION_UPDATE_NETBOX:
                self.log_info("Deleting node on NetBox.")
                node_actions.delete_netbox_node(self.job.user, self.conn, node_name)
            else:
                self.log_info("Ignoring issue.")
        elif node_comparison.issue == ComparisonIssueChoices.ISSUE_MISMATCH:
            if config.on_node_mismatch == SynchronizationActionChoices.ACTION_UPDATE_NETBOX:
                self.log_info("Updating node on NetBox.")
                node_actions.bulk_update_netbox_node(self.job.user, self.conn, node_name)
            else:
                self.log_info("Ignored.")
        else:
            self.log_info("No changes required.")

    def synchronize_lxc(self, config, lxc_comparison, node_name, vmid):
        if lxc_comparison.issue == ComparisonIssueChoices.ISSUE_NETBOX_MISSING:
            if config.on_lxc_proxmox_only == SynchronizationActionChoices.ACTION_UPDATE_NETBOX:
                self.log_info("Creating LXC on NetBox.")
                lxc_actions.create_netbox_lxc(self.job.user, self.conn, node_name, vmid)
            elif config.on_lxc_proxmox_only == SynchronizationActionChoices.ACTION_UPDATE_PROXMOX:
                self.log_info("Deleting LXC on Proxmox VE.")
                lxc_actions.delete_proxmox_lxc(self.job.user, self.conn, node_name, vmid)
            else:
                self.log_info("Ignoring issue.")
        elif lxc_comparison.issue == ComparisonIssueChoices.ISSUE_PROXMOX_MISSING:
            if config.on_lxc_netbox_only == SynchronizationActionChoices.ACTION_UPDATE_NETBOX:
                self.log_info("Deleting LXC on NetBox.")
                lxc_actions.delete_netbox_lxc(self.job.user, self.conn, node_name, vmid)
            elif config.on_lxc_netbox_only == SynchronizationActionChoices.ACTION_UPDATE_PROXMOX:
                self.log_info("Creating LXC on Proxmox VE.")
                lxc_actions.create_proxmox_lxc(self.job.user, self.conn, node_name, vmid)
            else:
                self.log_info("Ignoring issue.")
        elif lxc_comparison.issue == ComparisonIssueChoices.ISSUE_MISMATCH:
            if config.on_lxc_mismatch == SynchronizationActionChoices.ACTION_UPDATE_NETBOX:
                self.log_info("Updating LXC on NetBox.")
                lxc_actions.bulk_update_netbox_lxc(self.job.user, self.conn, node_name, vmid)
            elif config.on_lxc_mismatch == SynchronizationActionChoices.ACTION_UPDATE_PROXMOX:
                self.log_info("Updating LXC on Proxmox VE.")
                lxc_actions.bulk_update_proxmox_lxc(self.job.user, self.conn, node_name, vmid)
            else:
                self.log_info("Ignoring issue.")
        else:
            self.log_info("No changes required.")

    def synchronize_qemu(self, config, qemu_comparison, node_name, vmid):
        if qemu_comparison.issue == ComparisonIssueChoices.ISSUE_NETBOX_MISSING:
            if config.on_qemu_proxmox_only == SynchronizationActionChoices.ACTION_UPDATE_NETBOX:
                self.log_info("Creating QEMU on NetBox.")
                qemu_actions.create_netbox_qemu(self.job.user, self.conn, node_name, vmid)
            elif config.on_qemu_proxmox_only == SynchronizationActionChoices.ACTION_UPDATE_PROXMOX:
                self.log_info("Deleting QEMU on Proxmox VE.")
                qemu_actions.delete_proxmox_qemu(self.job.user, self.conn, node_name, vmid)
            else:
                self.log_info("Ignoring issue.")
        elif qemu_comparison.issue == ComparisonIssueChoices.ISSUE_PROXMOX_MISSING:
            if config.on_qemu_netbox_only == SynchronizationActionChoices.ACTION_UPDATE_NETBOX:
                self.log_info("Deleting QEMU on NetBox.")
                qemu_actions.delete_netbox_qemu(self.job.user, self.conn, node_name, vmid)
            elif config.on_qemu_netbox_only == SynchronizationActionChoices.ACTION_UPDATE_PROXMOX:
                self.log_info("Creating QEMU on Proxmox VE.")
                qemu_actions.create_proxmox_qemu(self.job.user, self.conn, node_name, vmid)
            else:
                self.log_info("Ignoring issue.")
        elif qemu_comparison.issue == ComparisonIssueChoices.ISSUE_MISMATCH:
            if config.on_qemu_mismatch == SynchronizationActionChoices.ACTION_UPDATE_NETBOX:
                self.log_info("Updating QEMU on NetBox.")
                qemu_actions.bulk_update_netbox_qemu(self.job.user, self.conn, node_name, vmid)
            elif config.on_qemu_mismatch == SynchronizationActionChoices.ACTION_UPDATE_PROXMOX:
                self.log_info("Updating QEMU on Proxmox VE.")
                qemu_actions.bulk_update_proxmox_qemu(self.job.user, self.conn, node_name, vmid)
            else:
                self.log_info("Ignoring issue.")
        else:
            self.log_info("No changes required.")


def enqueue(connection: ProxmoxConnection, request, config, schedule_at=None, interval=None):
    data = {
        "config": config,
        "log": [],
    }

    job = Job.enqueue(
        func=run,
        instance=connection,
        name="Netmox Synchronization",
        user=request.user,
        schedule_at=schedule_at,
        interval=interval,
        data=data,
        request=copy_safe_request(request),
    )

    return job


def run(data, request, job):
    job.start()

    conn = ProxmoxConnection.objects.get(pk=job.object_id)

    config = data.get("config", []) if data is not None else []
    script = Script(conn, job, config)

    logger = logging.getLogger(f"netmox.jobs.script")

    try:
        with transaction.atomic():
            script.synchronize()
        job.data = script.get_data()
        job.terminate()
    except Exception as e:
        if type(e) is AbortScript:
            script.log_failure(f"Script aborted with error: {e}")
            logger.error(f"Script aborted with error: {e}")
        else:
            stacktrace = traceback.format_exc()
            script.log_failure(f"An exception occurred: `{type(e).__name__}: {e}`\n```\n{stacktrace}\n```")
            logger.error(f"Exception raised during script execution: {e}")
        script.log_info("Database changes have been reverted due to error.")
        job.data = script.get_data()
        job.terminate(status=JobStatusChoices.STATUS_ERRORED)
        clear_webhooks.send(request)

    logger.info(f"Script completed in {job.duration}")

    # Schedule the next job if an interval has been set
    if job.interval:
        new_scheduled_time = job.scheduled + timedelta(minutes=job.interval)
        Job.enqueue(
            func=run,
            instance=job.object,
            name=job.name,
            user=job.user,
            schedule_at=new_scheduled_time,
            interval=job.interval,
            data={"config": config, "log": []},
            request=request,
        )
