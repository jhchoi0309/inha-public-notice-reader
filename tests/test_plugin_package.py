import json
import zipfile

from scripts import build_plugin_package


def test_private_package_uses_registered_app_without_bundled_mcp(tmp_path, monkeypatch):
    monkeypatch.setattr(build_plugin_package, "OUTPUT_DIR", tmp_path)
    archive = build_plugin_package.build(
        "https://inha-public-notice-reader-931874088638.asia-northeast3.run.app/mcp"
    )
    with zipfile.ZipFile(archive) as package:
        root = "inha-public-notice-reader/"
        manifest = json.loads(package.read(root + "plugin.json"))
        assert json.loads(package.read(root + "mcp.json"))["mcpServers"] == {}
        overlay = json.loads(package.read(root + ".codex-plugin/plugin.json"))
        apps = json.loads(package.read(root + ".app.json"))
        assert manifest["version"] == overlay["version"] == "0.1.1"
        assert manifest["extensions"]["com.openai"]["apps"] == "./.app.json"
        assert overlay["apps"] == "./.app.json"
        assert "mcpServers" not in overlay
        assert apps["apps"]["inha-public-notices"] == {
            "id": "asdk_app_6abc9e575500819186fe263b43ddcf51",
            "required": True,
        }
        for path in ("mcp.json", ".mcp.json"):
            assert json.loads(package.read(root + path))["mcpServers"] == {}
        assert package.read(root + "skills/inha-public-notices/SKILL.md").startswith(b"---\n")
        assert all(name.startswith(root) and ".." not in name.split("/")
                   for name in package.namelist())
        assert archive.name == "inha-public-notice-reader-0.1.1.zip"
