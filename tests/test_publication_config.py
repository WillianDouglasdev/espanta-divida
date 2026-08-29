import json
import tomllib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_vercel_config() -> dict:
    return json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))


def load_pyproject_config() -> dict:
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def test_vercel_config_uses_fastapi_native_routing_without_internal_rewrites() -> None:
    config = load_vercel_config()

    assert config["cleanUrls"] is True
    assert "rewrites" not in config


def test_pyproject_declares_vercel_fastapi_entrypoint() -> None:
    config = load_pyproject_config()

    assert config["project"]["scripts"]["app"] == "api.main:app"


def test_pyproject_preserves_pytest_configuration() -> None:
    config = load_pyproject_config()

    assert config["tool"]["pytest"]["ini_options"]["pythonpath"] == ["."]
    assert config["tool"]["pytest"]["ini_options"]["testpaths"] == ["tests"]
