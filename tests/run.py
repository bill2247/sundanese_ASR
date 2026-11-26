"""Run all unit tests and print a summary: python -m tests.run"""

import sys
import unittest
from pathlib import Path


def main() -> None:
    suite = unittest.defaultTestLoader.discover(str(Path(__file__).parent))  # same as: unittest discover -s tests
    result = unittest.TextTestRunner(verbosity=2).run(suite)

    failed = {test.id(): "GAGAL" for test, _ in result.failures}
    failed.update({test.id(): "ERROR" for test, _ in result.errors})
    skipped = len(result.skipped)
    passed = result.testsRun - len(failed) - skipped

    print("\n" + "=" * 60)
    print("RINGKASAN TEST")
    print("=" * 60)
    print(f"Total   : {result.testsRun}")
    print(f"Lulus   : {passed}")
    print(f"Gagal   : {len(result.failures)}  (hasil tidak sesuai harapan)")
    print(f"Error   : {len(result.errors)}  (kode crash saat test berjalan)")
    print(f"Dilewati: {skipped}")
    for name, status in sorted(failed.items()):
        print(f"  [{status}] {name}")
    print("-" * 60)
    print("SEMUA TEST LULUS" if result.wasSuccessful() else "ADA TEST YANG TIDAK LULUS, lihat detail di atas")
    print("=" * 60)
    sys.exit(0 if result.wasSuccessful() else 1)


if __name__ == "__main__":
    main()
