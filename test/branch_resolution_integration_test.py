import pathlib
import re
import subprocess
import sys
import tempfile

gcc, simulator = sys.argv[1:]
with tempfile.TemporaryDirectory() as directory:
    root = pathlib.Path(directory)
    for operand in (0, 1):
        source, elf, config = root / "branch.s", root / "branch.elf", root / "fault.txt"
        source.write_text(f""".globl _start
_start:
  li t0, {operand}
  beq t0, zero, taken
  li a0, 1
  j finish
taken:
  li a0, 2
finish:
  li a7, 93
  ecall
""")
        subprocess.run([gcc, "-march=rv64i", "-mabi=lp64", "-nostdlib", "-static",
                        "-Wl,-e,_start", "-Wl,--no-relax", str(source), "-o", str(elf)], check=True)
        for predictor in ("NT", "BPB"):
            for fault, expected in ((None, 2 if operand == 0 else 1),
                                    ("STUCK_AT_0", 1), ("STUCK_AT_1", 2),
                                    ("BIT_FLIP", 1 if operand == 0 else 2)):
                cmd = [simulator, str(elf), "-q", "-b", predictor]
                if fault:
                    config.write_text(f"type = branch_resolution\nfault = {fault}\nrate = 1.0\n")
                    cmd += ["-f", str(config)]
                result = subprocess.run(cmd, cwd=root, text=True, capture_output=True, timeout=10)
                match = re.search(r"Program return value:\s*\n\s*(-?\d+)", result.stdout)
                assert result.returncode == 0 and match and int(match.group(1)) == expected, (cmd, result.stdout, result.stderr)
