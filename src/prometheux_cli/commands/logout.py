"""`px logout` — remove the credentials `px login` stored."""

from __future__ import annotations

import os
import sys

import click

from .. import credentials
from ..sdk import SdkError, load_sdk


def _fail(message: str) -> None:
    click.echo(click.style("FAIL", fg="red", bold=True) + f": {message}", err=True)
    sys.exit(1)


def _revoke(url: str, token: str) -> None:
    """Revoke the stored token, not whatever PMTX_TOKEN holds."""
    try:
        px = load_sdk()
        px.config.set(credentials.ENV_URL, url)
        px.config.set(credentials.ENV_TOKEN, token)
        px.revoke_token()
    except SdkError as exc:
        _fail(f"{exc}\nThe credentials were not removed.")
    except Exception as exc:  # noqa: BLE001 - surface any SDK/HTTP error cleanly
        _fail(
            f"could not revoke the token on {url}: {exc}\n"
            "The credentials were not removed. Run `px logout` without --revoke to remove "
            "them anyway."
        )
    click.echo(f"Revoked the token on {url}.")


@click.command()
@click.option(
    "--revoke",
    is_flag=True,
    help="Also revoke the stored token on the platform before removing it.",
)
def logout(revoke: bool) -> None:
    """Remove the credentials `px login` stored in ~/.prometheux/config.json.

    The token stays valid on the platform, since it may also be in use elsewhere
    (CI, other tools); pass --revoke to revoke it too.
    """
    path = credentials.config_path()
    if not path.is_file():
        click.echo(f"Not logged in: there are no stored credentials at {path}.")
    else:
        saved = credentials.load()
        if revoke:
            token = saved.get("token")
            if not token:
                _fail(f"{path} holds no token to revoke. Run `px logout` without --revoke.")
            _revoke(saved.get("url") or credentials.DEFAULT_URL, token)
        credentials.clear()
        click.echo(click.style("Removed", fg="green", bold=True) + f" the credentials in {path}.")

    if os.environ.get(credentials.ENV_TOKEN):
        click.echo(
            f"Note: {credentials.ENV_TOKEN} is set in the environment, so px stays "
            "authenticated with it. Unset it to log out completely.",
            err=True,
        )
