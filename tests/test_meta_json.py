import json
import subprocess
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "unity-offline-check"


def test_json_report_before_and_after_fix(tmp_path):
    assets = tmp_path / "Assets"
    assets.mkdir()
    (assets / "Player.cs").touch()
    orphan = assets / "Deleted.cs.meta"
    orphan.touch()
    command = [str(CLI), "meta", "--assets", str(assets), "--json"]

    def report(*flags, status):
        result = subprocess.run([*command, *flags], capture_output=True, text=True)
        assert result.returncode == status, result.stderr
        return json.loads(result.stdout)

    assert report(status=1) == {
        "missing": ["Assets/Player.cs"], "orphans": ["Assets/Deleted.cs.meta"], "fixed": [],
    }
    assert report("--fix", status=1) == {
        "missing": [], "orphans": ["Assets/Deleted.cs.meta"], "fixed": ["Assets/Player.cs.meta"],
    }
    assert (assets / "Player.cs.meta").is_file()
    orphan.unlink()
    assert report("--fix", status=0) == {"missing": [], "orphans": [], "fixed": []}
