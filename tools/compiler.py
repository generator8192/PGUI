import ast
import builtins
import random
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path

RESERVED = set(dir(builtins)) | {
    "__name__", "__main__", "__file__", "__bundle_dir__",
    "load", "read_manifest", "main", "run"
}

class SafeFunctionObfuscator(ast.NodeTransformer):
    def visit_FunctionDef(self, node: ast.FunctionDef):
        local_names = set()
        for arg in node.args.posonlyargs + node.args.args + node.args.kwonlyargs:
            local_names.add(arg.arg)
        if node.args.vararg:
            local_names.add(node.args.vararg.arg)
        if node.args.kwarg:
            local_names.add(node.args.kwarg.arg)

        forbidden = set(RESERVED)
        for child in ast.walk(node):
            if isinstance(child, (ast.Global, ast.Nonlocal)):
                forbidden.update(child.names)
            elif isinstance(child, (ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                for sub in ast.walk(child):
                    if isinstance(sub, ast.Name):
                        forbidden.add(sub.id)
                    elif isinstance(sub, ast.arg):
                        forbidden.add(sub.arg)

        for child in ast.walk(node):
            if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Store):
                if child.id not in forbidden and not child.id.startswith("__"):
                    local_names.add(child.id)

        mapping = {
            name: f"_O0{i}lI{random.randint(10, 99)}"
            for i, name in enumerate(local_names, 1)
            if name not in forbidden
        }

        for arg in node.args.posonlyargs + node.args.args + node.args.kwonlyargs:
            if arg.arg in mapping:
                arg.arg = mapping[arg.arg]
        if node.args.vararg and node.args.vararg.arg in mapping:
            node.args.vararg.arg = mapping[node.args.vararg.arg]
        if node.args.kwarg and node.args.kwarg.arg in mapping:
            node.args.kwarg.arg = mapping[node.args.kwarg.arg]

        for child in ast.walk(node):
            if isinstance(child, ast.Name) and child.id in mapping:
                child.id = mapping[child.id]
            elif isinstance(child, ast.ExceptHandler) and child.name in mapping:
                child.name = mapping[child.name]

        return node

def obfuscate_file(src_file: Path, dst_file: Path):
    source = src_file.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(src_file))
    new_tree = SafeFunctionObfuscator().visit(tree)
    ast.fix_missing_locations(new_tree)

    fake_check = ast.parse(
        f"if ({random.randint(100, 999)} * 2) == 0:\n"
        f"    raise RuntimeError('corrupted')\n"
    ).body
    new_tree.body = fake_check + new_tree.body

    dst_file.write_text(ast.unparse(new_tree), encoding="utf-8")

if len(sys.argv) < 2:
    print("fatal error: no input files")
    sys.exit(1)

input_path = Path(sys.argv[1])
if not input_path.exists():
    print(f"error: {input_path}: No such file or directory")
    sys.exit(1)

if "-o" in sys.argv:
    o_index = sys.argv.index("-o")
    if o_index + 1 >= len(sys.argv):
        print("error: missing filename after '-o'")
        sys.exit(1)
    out = Path(sys.argv[o_index + 1])
else:
    out = Path(input_path.stem + ".epp")

with tempfile.TemporaryDirectory() as tmp:
    stage_dir = Path(tmp) / "bundle"
    stage_dir.mkdir()

    if input_path.is_dir():
        if not (input_path / "main.py").is_file():
            print(f"error: {input_path}: missing main.py entry point")
            sys.exit(1)

        for item in input_path.rglob("*"):
            rel = item.relative_to(input_path)
            if "__pycache__" in rel.parts or item.suffix == ".epp":
                continue
            target = stage_dir / rel
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            elif item.suffix == ".py":
                target.parent.mkdir(parents=True, exist_ok=True)
                obfuscate_file(item, target)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, target)
    else:
        obfuscate_file(input_path, stage_dir / input_path.name)

    out.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out, "w:gz") as tar:
        for item in stage_dir.iterdir():
            tar.add(item, arcname=item.name)

