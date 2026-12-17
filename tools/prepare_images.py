#!/usr/bin/env python3
"""
prepare_images.py - for whoever BUILDS the package (not needed by the person using it).

starter_recipes.json refers to pictures with plain-ASCII file names (e.g. "images/Black Bean Puree.jpg").
Pictures whose original names had accents (Saute, Jalapeno, ...) must be renamed the same way, otherwise
they can break when the folder is zipped on one computer and unzipped on another.

Copy your images into the package's images/ folder, then run from the package folder:

    python tools/prepare_images.py          # report only: shows what would change
    python tools/prepare_images.py --fix    # rename accented files, then re-check

It never deletes anything and never touches files outside this package.
"""
import json
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def main():
    fix = "--fix" in sys.argv[1:]
    starter = json.loads((ROOT / "starter_recipes.json").read_text(encoding="utf-8"))["recipes"]
    wanted = [r.get("image", "") for r in starter if str(r.get("image", "")).startswith("images/")]
    img_dir = ROOT / "images"
    if not img_dir.is_dir():
        sys.exit("No images folder at %s - copy your images folder in first." % img_dir)

    have = {}
    for f in img_dir.iterdir():
        if f.is_file():
            have.setdefault(fold(f.name).lower(), []).append(f)

    renamed = missing = ok = 0
    missing_names = []
    for w in wanted:
        name = w[len("images/"):]
        exact = img_dir / name
        if exact.exists() and exact.name == name:
            ok += 1
            continue
        candidates = have.get(name.lower(), [])
        if candidates and candidates[0].name != name:
            if fix:
                candidates[0].rename(img_dir / name)
            renamed += 1
        elif not candidates:
            missing += 1
            missing_names.append(name)

    verb = "renamed" if fix else "would be renamed"
    print("Recipes with a local picture: %d" % len(wanted))
    print("  already correct:  %d" % ok)
    print("  %s: %d" % (verb, renamed))
    print("  not found:        %d" % missing)
    for n in missing_names[:10]:
        print("     -", n)
    if missing > 10:
        print("     ... and %d more" % (missing - 10))
    if renamed and not fix:
        print("\nRun again with --fix to apply the renames.")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
