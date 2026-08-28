import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_vercel_config() -> dict:
    return json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))


def test_vercel_config_exposes_landing_and_app_routes() -> None:
    config = load_vercel_config()
    rewrites = config["rewrites"]

    assert config["cleanUrls"] is True
    assert {"source": "/", "destination": "/frontend/index.html"} in rewrites
    assert {"source": "/app", "destination": "/frontend/app.html"} in rewrites


def test_vercel_config_routes_current_fastapi_surface() -> None:
    rewrites = load_vercel_config()["rewrites"]
    route_sources = {rewrite["source"] for rewrite in rewrites}

    for source in (
        "/demo/(.*)",
        "/profiles/(.*)",
        "/transactions/(.*)",
        "/debts/(.*)",
        "/health",
        "/health/(.*)",
    ):
        assert source in route_sources


def test_vercel_static_fallback_stays_last() -> None:
    rewrites = load_vercel_config()["rewrites"]

    assert rewrites[-1] == {"source": "/(.*)", "destination": "/frontend/$1"}
