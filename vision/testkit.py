"""Tiny test runner in the style of demo/test_coach.py: runs every test_* function, prints PASS/FAIL, exits 1 on failure."""
import sys, traceback


def run(namespace):
    tests = [(n, f) for n, f in sorted(namespace.items()) if n.startswith("test_") and callable(f)]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print("PASS -", name)
        except Exception:
            failed += 1
            print("FAIL -", name)
            traceback.print_exc()
    print(f"\n{len(tests) - failed}/{len(tests)} tests passed")
    sys.exit(1 if failed else 0)
