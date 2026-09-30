from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_SOURCE = ROOT / "plugin" / "inha-public-notice-reader"
OUTPUT_DIR = ROOT / "plugin-dist"


def validate_endpoint(value: str) -> str:
    parsed = urlparse(value)
    hostname = (parsed.hostname or "").casefold()
    if parsed.scheme != "https" or not hostname or parsed.path.rstrip("/") != "/mcp":
        raise ValueError("endpoint must be a verified HTTPS URL ending in /mcp")
    if hostname in {"localhost", "127.0.0.1", "::1"} or hostname.endswith(".example.com"):
        raise ValueError("placeholder and local endpoints are not allowed in the plugin package")
    return value.rstrip("/")


def build(endpoint: str) -> Path:
    endpoint = validate_endpoint(endpoint)
    OUTPUT_DIR.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temp_dir:
        package_root = Path(temp_dir) / PLUGIN_SOURCE.name
        shutil.copytree(PLUGIN_SOURCE, package_root)
        mcp_config = {
            "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
            "mcpServers": {
                "inha-public-notices": {
                    "type": "streamable-http",
                    "url": endpoint,
                }
            },
        }
        (package_root / "mcp.json").write_text(
            json.dumps(mcp_config, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        archive_base = OUTPUT_DIR / "inha-public-notice-reader-0.1.0"
        archive = shutil.make_archive(str(archive_base), "zip", Path(temp_dir), package_root.name)
    return Path(archive)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("usage: build_plugin_package.py https://verified-host/mcp")
    print(build(sys.argv[1]))


if __name__ == "__main__":
    main()
