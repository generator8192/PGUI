import sys
import subprocess

args = sys.argv[1:]

if not args:
    print("Usage: run <command> [args...]")
else:
    try:
        result = subprocess.run(args)
        if result.returncode != 0:
            print(f"[Process exited with code {result.returncode}]")
    except FileNotFoundError:
        print(f"pos: {args[0]}: command not found")
    except Exception as e:
        print(f"pos: error running {args[0]}: {e}")

