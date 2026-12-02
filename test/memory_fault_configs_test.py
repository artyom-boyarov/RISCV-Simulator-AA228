import itertools
from pathlib import Path
import subprocess
import sys
import tempfile

root, simulator = Path(sys.argv[1]), sys.argv[2]
expected = set(itertools.product(range(12), ("STUCK_AT_0", "STUCK_AT_1", "BIT_FLIP"), (0.5, 1.0)))
found = {}
with tempfile.TemporaryDirectory() as directory:
    for path in (root / "faults").rglob("*.txt"):
        properties = {}
        for raw in path.read_text().splitlines():
            line = raw.split("#", 1)[0].strip()
            if "=" in line:
                key, value = (part.strip() for part in line.split("=", 1))
                properties[key] = value
        if properties.get("type") != "memory":
            continue
        kind = properties["fault"]
        rate = float(properties.get("rate", 0.5 if kind == "BIT_FLIP" else 1.0))
        config = (int(properties["bit"]), kind, rate)
        assert config in expected, (path, config)
        assert path.parent == root / "faults" / "memory", path
        assert config not in found, (path, found[config])
        found[config] = path
        # Configuration parsing precedes loading the intentionally missing ELF.
        result = subprocess.run([simulator, str(Path(directory) / "missing.riscv"), "-f", str(path)],
                                cwd=directory, capture_output=True, text=True, timeout=10)
        assert result.returncode != 0 and "Fail to load ELF file" in result.stderr, (path, result.stderr)
        assert "Fault configuration error" not in result.stderr, (path, result.stderr)
assert set(found) == expected, expected - set(found)
