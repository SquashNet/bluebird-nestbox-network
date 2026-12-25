#!/usr/bin/env python3
"""Runs every test file in this folder and exits nonzero if any test fails.
  python3 tests/run.py               all tests
  python3 tests/run.py nestrelay     only test files whose name contains "nestrelay"
The tests use stand-in commands (tests/fakes). They show what the scripts do
with fake nmcli, iw and curl output, not how a Pi behaves.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


def main(argv):
    pattern = argv[0] if argv else ""
    sys.path.insert(0, HERE)
    names = sorted(n[:-3] for n in os.listdir(HERE)
                   if n.startswith("test_") and n.endswith(".py") and pattern in n)
    if not names:
        print("No test files match '%s'." % pattern)
        return 2
    suite = unittest.defaultTestLoader.loadTestsFromNames(names)
    result = unittest.TextTestRunner(verbosity=2, buffer=True).run(suite)
    if not result.wasSuccessful():
        print("FAILED (stand-in commands, not a Pi).")
        return 1
    print("All %d test files passed (stand-in commands, not a Pi)." % len(names))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
