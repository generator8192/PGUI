import sys
import os
import json
import tarfile
import tempfile
import runpy
from pathlib import Path

if os.name != "posix":
    print("i dont like your system")
    sys.exit(1)

root = Path(".")


def read_manifest(filepath: Path) -> dict:
    if not tarfile.is_tarfile(filepath):
        return {}
    with tarfile.open(filepath, "r:gz") as tar:
        try:
            f = tar.extractfile("manifest.json")
            if f:
                return json.loads(f.read().decode("utf-8"))
        except KeyError:
            pass
    return {}


def load(filepath: Path):
    if not filepath.is_file() or not tarfile.is_tarfile(filepath):
        print("bad binary")
        sys.exit(1)

    with tempfile.TemporaryDirectory(prefix="pyos_") as tmp:
        tmp_dir = Path(tmp)

        with tarfile.open(filepath, "r:gz") as tar:
            tar.extractall(tmp_dir, filter="data")

        entry = tmp_dir / "main.py"
        if not entry.is_file():
            alt_entry = tmp_dir / f"{filepath.stem}.py"
            if alt_entry.is_file():
                entry = alt_entry
            else:
                print(f"entry point not found in {filepath.name}")
                sys.exit(1)

        sys.path.insert(0, str(tmp_dir))
        try:
            ns = runpy.run_path(
                str(entry),
                init_globals={
                    "load": load,
                    "read_manifest": read_manifest,
                    "__bundle_dir__": tmp_dir,
                },
                run_name="__main__",
            )
            return ns
        finally:
            if str(tmp_dir) in sys.path:
                sys.path.remove(str(tmp_dir))


if len(sys.argv) > 1:
    sys.argv = sys.argv[1:]
    load(Path(sys.argv[0]))
else:
    try:
        mainfile = next(root.rglob("main.epp"))
        load(mainfile)
    except StopIteration:
        print("main.epp not found")
        sys.exit(1)

