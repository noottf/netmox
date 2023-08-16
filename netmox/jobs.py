import logging
import traceback
from datetime import timedelta

from django.db import transaction
from core.choices import JobStatusChoices
from core.models import Job
from extras.context_managers import change_logging
from extras.signals import clear_webhooks
from netmox.synchronization.lxc import LxcComparison
from netmox.synchronization.lxc.actions import create_netbox_lxc, delete_netbox_lxc, bulk_update_netbox_lxc
from netmox.synchronization.qemu import QemuComparison
from netmox.synchronization.qemu.actions import create_netbox_qemu, delete_netbox_qemu, bulk_update_netbox_qemu
from utilities.exceptions import AbortTransaction, AbortScript
from utilities.utils import copy_safe_request

from netmox.choices import ComparisonIssueChoices
from netmox.models import ProxmoxConnection
from netmox.synchronization.nodes import compare_node_lists
from netmox.synchronization.nodes.actions import create_netbox_node, delete_netbox_node, bulk_update_netbox_node


def enqueue(connection: ProxmoxConnection, request, data=None, schedule_at=None, interval=None, commit=True):
    # if data is None:
    #    data = {}

    job = Job.enqueue(
        func=run,
        instance=connection,
        name="Netmox Synchronization",
        user=request.user,
        schedule_at=schedule_at,
        interval=interval,
        data=data,
        request=copy_safe_request(request),
        commit=commit
    )

    return job


def run(data, request, job, commit=True, **kwargs):
    job.start()

    conn = ProxmoxConnection.objects.get(pk=job.object_id)

    logger = logging.getLogger(f"netmox.synchronization")
    logger.info(f"Running Netmox job (commit={commit})")

    def _run():
        try:
            try:
                with transaction.atomic():
                    # script.output = script.run(data=data, commit=commit)
                    synchronize(user=job.user, conn=conn, data=data)
                    if not commit:
                        raise AbortTransaction()
            except AbortTransaction:
                # script.log_info("Database changes have been reverted automatically.")
                clear_webhooks.send(request)
            # job.data = ScriptOutputSerializer(script).data
            job.terminate()
        except Exception as e:
            if type(e) is AbortScript:
                # script.log_failure(f"Script aborted with error: {e}")
                logger.error(f"Script aborted with error: {e}")
            else:
                # stacktrace = traceback.format_exc()
                # script.log_failure(f"An exception occurred: `{type(e).__name__}: {e}`\n```\n{stacktrace}\n```")
                logger.error(f"Exception raised during script execution: {e}")
            # script.log_info("Database changes have been reverted due to error.")
            # job.data = ScriptOutputSerializer(script).data
            job.terminate(status=JobStatusChoices.STATUS_ERRORED)
            clear_webhooks.send(request)

        logger.info(f"Script completed in {job.duration}")

    if commit:
        with change_logging(request):
            _run()
    else:
        _run()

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
            data=data,
            request=request,
            commit=commit
        )


def synchronize(user, conn, data):
    node_comparisons = compare_node_lists(conn)
    print(f"{len(node_comparisons)} nodes found. Synchronizing:")

    for node_comparison in node_comparisons:
        node_name = node_comparison.name
        print(f"Node '{node_name}': {node_comparison.issue}")

        try:
            if node_comparison.issue == ComparisonIssueChoices.ISSUE_NETBOX_MISSING:
                if True:  # todo
                    print("Creating node on NetBox.")
                    create_netbox_node(user, conn, node_name)
            elif node_comparison.issue == ComparisonIssueChoices.ISSUE_PROXMOX_MISSING:
                if True:  # todo
                    print("Deleting node on NetBox.")
                    delete_netbox_node(user, conn, node_name)
            elif node_comparison.issue == ComparisonIssueChoices.ISSUE_MISMATCH:
                if True:  # todo
                    print("Updating node on NetBox.")
                    bulk_update_netbox_node(user, conn, node_name)
        except Exception as e:
            print(f"Could not update node '{node_name}' due to exception '{e}'.")
            print(traceback.format_exc())

        print(f"{len(node_comparison.lxc_vmids)} LXC containers on node '{node_name}' found. Synchronizing:")
        for vmid in node_comparison.lxc_vmids:

            lxc_comparison = LxcComparison(conn, node_name, vmid)
            print(f"LXC '{vmid}': {lxc_comparison.issue}")

            try:
                if lxc_comparison.issue == ComparisonIssueChoices.ISSUE_NETBOX_MISSING:
                    if True:  # todo
                        print("Creating LXC on NetBox.")
                        create_netbox_lxc(user, conn, node_name, vmid)
                elif lxc_comparison.issue == ComparisonIssueChoices.ISSUE_PROXMOX_MISSING:
                    if True:  # todo
                        print("Deleting LXC on NetBox.")
                        delete_netbox_lxc(user, conn, node_name, vmid)
                elif lxc_comparison.issue == ComparisonIssueChoices.ISSUE_MISMATCH:
                    if True:  # todo
                        print("Updating LXC on NetBox.")
                        bulk_update_netbox_lxc(user, conn, node_name, vmid)
            except Exception as e:
                print(f"Could not update LXC '{vmid}' due to exception '{e}'.")
                print(traceback.format_exc())

        print(f"{len(node_comparison.qemu_vmids)} QEMU virtual machines on node '{node_name}' found. Synchronizing:")
        for vmid in node_comparison.qemu_vmids:

            qemu_comparison = QemuComparison(conn, node_name, vmid)
            print(f"QEMU '{vmid}': {qemu_comparison.issue}")

            try:
                if qemu_comparison.issue == ComparisonIssueChoices.ISSUE_NETBOX_MISSING:
                    if True:  # todo
                        print("Creating QEMU on NetBox.")
                        create_netbox_qemu(user, conn, node_name, vmid)
                elif qemu_comparison.issue == ComparisonIssueChoices.ISSUE_PROXMOX_MISSING:
                    if True:  # todo
                        print("Deleting QEMU on NetBox.")
                        delete_netbox_qemu(user, conn, node_name, vmid)
                elif qemu_comparison.issue == ComparisonIssueChoices.ISSUE_MISMATCH:
                    if True:  # todo
                        print("Updating QEMU on NetBox.")
                        bulk_update_netbox_qemu(user, conn, node_name, vmid)
            except Exception as e:
                print(f"Could not update QEMU '{vmid}' due to exception '{e}'.")
                print(traceback.format_exc())

    print("Synchronization complete.")




