import json
from pathlib import Path

from click.testing import CliRunner

from prometheux_cli.cli import cli
from prometheux_cli.commands import logout as logout_cmd


class _Config:
    def __init__(self):
        self.values = {}

    def set(self, key, value):
        self.values[key] = value


class _FakeSdk:
    def __init__(self, fail=False):
        self.config = _Config()
        self.fail = fail
        self.revoked_with = None

    def revoke_token(self):
        if self.fail:
            raise Exception("Auth revoke token failed: Token already revoked")
        self.revoked_with = dict(self.config.values)


def _logged_in(tmp_path: Path, monkeypatch, url="https://a.example/u1", token="stored-token"):
    monkeypatch.setenv("PROMETHEUX_HOME", str(tmp_path))
    monkeypatch.delenv("PMTX_TOKEN", raising=False)
    (tmp_path / "config.json").write_text(json.dumps({"url": url, "token": token}))
    return tmp_path / "config.json"


def test_logout_removes_credentials(tmp_path: Path, monkeypatch):
    path = _logged_in(tmp_path, monkeypatch)
    result = CliRunner().invoke(cli, ["logout"])
    assert result.exit_code == 0, result.output
    assert not path.exists()
    assert "Removed" in result.output


def test_logout_when_not_logged_in(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("PROMETHEUX_HOME", str(tmp_path))
    monkeypatch.delenv("PMTX_TOKEN", raising=False)
    result = CliRunner().invoke(cli, ["logout"])
    assert result.exit_code == 0, result.output
    assert "Not logged in" in result.output


def test_logout_warns_about_env_token(tmp_path: Path, monkeypatch):
    path = _logged_in(tmp_path, monkeypatch)
    monkeypatch.setenv("PMTX_TOKEN", "env-token")
    result = CliRunner().invoke(cli, ["logout"])
    assert result.exit_code == 0, result.output
    assert not path.exists()
    assert "PMTX_TOKEN is set" in result.output


def test_logout_revoke_uses_the_stored_token(tmp_path: Path, monkeypatch):
    path = _logged_in(tmp_path, monkeypatch)
    monkeypatch.setenv("PMTX_TOKEN", "env-token")
    fake = _FakeSdk()
    monkeypatch.setattr(logout_cmd, "load_sdk", lambda: fake)
    result = CliRunner().invoke(cli, ["logout", "--revoke"])
    assert result.exit_code == 0, result.output
    assert fake.revoked_with == {"JARVISPY_URL": "https://a.example/u1", "PMTX_TOKEN": "stored-token"}
    assert not path.exists()


def test_logout_revoke_failure_keeps_credentials(tmp_path: Path, monkeypatch):
    path = _logged_in(tmp_path, monkeypatch)
    monkeypatch.setattr(logout_cmd, "load_sdk", lambda: _FakeSdk(fail=True))
    result = CliRunner().invoke(cli, ["logout", "--revoke"])
    assert result.exit_code == 1
    assert path.exists()
    assert "were not removed" in result.output


def test_logout_revoke_without_stored_token(tmp_path: Path, monkeypatch):
    monkeypatch.setenv("PROMETHEUX_HOME", str(tmp_path))
    monkeypatch.delenv("PMTX_TOKEN", raising=False)
    path = tmp_path / "config.json"
    path.write_text("not json")
    monkeypatch.setattr(logout_cmd, "load_sdk", lambda: _FakeSdk())
    result = CliRunner().invoke(cli, ["logout", "--revoke"])
    assert result.exit_code == 1
    assert path.exists()
