"""`px snapshot` — point-in-time snapshots of a server project.

A snapshot captures a project's full state so you can roll back. `px apply`
already snapshots before it writes (unless `--no-snapshot`); these subcommands
let you list, create, restore, and delete snapshots directly.
"""

from __future__ import annotations

import sys

import click

from ..sdk import SdkError, connected_sdk


@click.group()
def snapshot() -> None:
    """Manage project snapshots (list / create / restore / delete)."""


def _connect():
    try:
        return connected_sdk(require_token=True)
    except SdkError as exc:
        click.echo(click.style("FAIL", fg="red", bold=True) + f": {exc}", err=True)
        sys.exit(1)


def _fail(msg: str) -> None:
    click.echo(click.style("FAIL", fg="red", bold=True) + f": {msg}", err=True)
    sys.exit(1)


@snapshot.command("list")
@click.argument("project_id")
def list_cmd(project_id: str) -> None:
    """List snapshots of PROJECT_ID, newest first."""
    px, url, _ = _connect()
    try:
        snaps = px.list_snapshots(project_id) or []
    except Exception as exc:  # noqa: BLE001
        _fail(str(exc))
    if not snaps:
        click.echo(f"No snapshots for project {project_id}.")
        return
    click.echo(click.style(f"Snapshots of {project_id} at {url}:", bold=True))
    for s in snaps:
        sid = str(s.get("id") or "")
        created = str(s.get("created_at") or s.get("timestamp") or "")[:19]
        desc = s.get("description") or ""
        click.echo(f"  {sid:<38}  {created:<19}  {desc}")
    click.echo(f"\n  {len(snaps)} snapshot(s). Restore with: px snapshot restore {project_id} <id>")


@snapshot.command("create")
@click.argument("project_id")
@click.option("--description", "-d", default=None, help="Optional label for the snapshot.")
def create_cmd(project_id: str, description: str) -> None:
    """Create a snapshot of PROJECT_ID."""
    px, _, _ = _connect()
    try:
        res = px.create_snapshot(project_id, description=description) or {}
    except Exception as exc:  # noqa: BLE001
        _fail(str(exc))
    sid = res.get("id") if isinstance(res, dict) else res
    click.echo(click.style("Created snapshot", fg="green", bold=True) + f" {sid} of {project_id}.")


@snapshot.command("restore")
@click.argument("project_id")
@click.argument("snapshot_id")
@click.option("--no-safety", is_flag=True, help="Skip the automatic pre-restore safety snapshot.")
@click.option("--yes", "-y", "assume_yes", is_flag=True, help="Skip the confirmation prompt.")
def restore_cmd(project_id: str, snapshot_id: str, no_safety: bool, assume_yes: bool) -> None:
    """Restore PROJECT_ID to SNAPSHOT_ID (overwrites current state)."""
    if not assume_yes and not click.confirm(
        f"Restore {project_id} to snapshot {snapshot_id}? This overwrites its current state.",
        default=False,
    ):
        click.echo("Aborted.")
        sys.exit(1)
    px, _, _ = _connect()
    try:
        px.restore_snapshot(snapshot_id, project_id, create_safety_snapshot=not no_safety)
    except Exception as exc:  # noqa: BLE001
        _fail(str(exc))
    click.echo(click.style("Restored", fg="green", bold=True) + f" {project_id} to snapshot {snapshot_id}.")


@snapshot.command("delete")
@click.argument("project_id")
@click.argument("snapshot_id")
@click.option("--yes", "-y", "assume_yes", is_flag=True, help="Skip the confirmation prompt.")
def delete_cmd(project_id: str, snapshot_id: str, assume_yes: bool) -> None:
    """Delete SNAPSHOT_ID of PROJECT_ID."""
    if not assume_yes and not click.confirm(
        f"Permanently delete snapshot {snapshot_id}?", default=False
    ):
        click.echo("Aborted.")
        sys.exit(1)
    px, _, _ = _connect()
    try:
        px.delete_snapshot(snapshot_id, project_id)
    except Exception as exc:  # noqa: BLE001
        _fail(str(exc))
    click.echo(click.style("Deleted snapshot", fg="green", bold=True) + f" {snapshot_id}.")
