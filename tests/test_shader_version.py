import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import offline_shader_compile as shader


@pytest.mark.parametrize(("compiler", "editor", "expected"), [
    ("dxc", "2022.3.40f1", "20223"),
    ("fxc", "6000.3.28f1", "60003"),
    ("fxc", "2021.2.0b3", "20212"),
    ("dxc", None, "60003"),
    ("dxc", "invalid", "60003"),
])
def test_project_version_reaches_compiler(tmp_path, monkeypatch, compiler, editor, expected):
    assets = tmp_path / "Assets"
    assets.mkdir()
    (assets / "Probe.hlsl").write_text("float Example() { return 1; }\n")
    if editor is not None:
        settings = tmp_path / "ProjectSettings"
        settings.mkdir()
        (settings / "ProjectVersion.txt").write_text(f"m_EditorVersion: {editor}\n")

    calls = []

    def capture(command):
        calls.append(command)
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(shader, "find_compiler", lambda _: (Path(compiler), "test"))
    monkeypatch.setattr(shader, "run_compiler", capture)
    assert shader.main(["--project", str(tmp_path)]) == 0
    assert len(calls) == 1
    assert f"UNITY_VERSION={expected}" in calls[0]
