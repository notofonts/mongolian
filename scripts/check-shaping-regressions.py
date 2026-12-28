#!/usr/bin/env python3
"""Assert the eight glyph-selection regressions documented in upstream issue #56.

Run after building the Google Fonts/full TTF:
  python3 scripts/check-shaping-regressions.py [path/to/font.ttf]

Requires HarfBuzz's hb-shape executable. This intentionally checks glyph names,
not rasterized appearance; browser layout is tested separately.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

FONT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    "fonts/NotoSansMongolian/googlefonts/ttf/NotoSansMongolian-Regular.ttf"
)

# Each tuple is (label, Unicode codepoints, required glyph-name fragments,
# forbidden regression glyph-name fragments). Expectations are transcribed
# from notofonts/mongolian#56, using the v3.002 output as the known-good baseline.
CASES = [
    (
        "ᠤᠬᠠᠭᠠᠷᠠᠯ",
        "U+1824,U+182C,U+1820,U+182D,U+1820,U+1837,U+1820,U+182F",
        ("182D.Hx.medi",),
        ("182D.H.medi",),
    ),
    (
        "ᠵᠠᠭᠤᠨ",
        "U+1835,U+1820,U+182D,U+1824,U+1828",
        ("182D.Hx.medi",),
        ("182D.H.medi",),
    ),
    (
        "ᠰᠤᠷᠬᠤ",
        "U+1830,U+1824,U+1837,U+182C,U+1824",
        ("182C.H.medi", "1824.U.fina"),
        ("182C_u1824.GO.fina",),
    ),
    (
        "ᠵᠣᠬᠢᠶᠠᠯ",
        "U+1835,U+1823,U+182C,U+1822,U+1836,U+1820,U+182F",
        ("GI.medi",),
        ("1822.I.medi",),
    ),
    (
        "ᠠᠰᠠᠭᠤᠭᠰᠠᠨ",
        "U+1820,U+1830,U+1820,U+182D,U+1824,U+182D,U+1830,U+1820,U+1828",
        ("182D.Hx.medi",),
        (),
    ),
    (
        "ᠲᠠᠭᠠᠨ",
        "U+1832,U+1820,U+182D,U+1820,U+1828",
        ("182D.Hx.medi",),
        ("182D.H.medi",),
    ),
    (
        "ᠴᠠᠮᠬᠠᠭ",
        "U+1834,U+1820,U+182E,U+182C,U+1820,U+182D",
        ("182C.H.medi", "1820.A.medi"),
        ("182C_u1820.GA.medi",),
    ),
    (
        "ᠨᠢᠭᠤᠷᠳᠠᠬᠤ",
        "U+1828,U+1822,U+182D,U+1824,U+1837,U+1833,U+1820,U+182C,U+1824",
        ("182D.Hx.medi", "1824.O.medi"),
        ("182D_u1824.GO.medi",),
    ),
]


# MVS shaping must also run in vertical writing. Verify default feature activation
# in both directions against the actual glyphs selected by HarfBuzz.
MVS_CASE = (
    "ᠰᠢᠨ᠎ᠡ",
    "U+1830,U+1822,U+1828,U+180E,U+1821",
)
MVS_REQUIRED = ("u1828.N.fina.mvs", "mvs.narrow", "u1821.Aa.isol")

def check_mvs_direction(hb_shape: str, direction: str) -> bool:
    label, codepoints = MVS_CASE
    command = [hb_shape, f"--direction={direction}", "--language=mn",
               "--script=Mong", "-u", codepoints, str(FONT)]
    if direction == "ttb":
        command.insert(1, "--features=rclt=1")
    result = subprocess.run(command, text=True, capture_output=True, check=False)
    if result.returncode:
        print(f"FAIL {label} ({direction}): hb-shape exited {result.returncode}")
        print(result.stderr.strip())
        return False
    output = result.stdout.strip()
    missing = [name for name in MVS_REQUIRED if name not in output]
    if missing:
        print(f"FAIL {label} ({direction})")
        print("  missing expected glyph(s): " + ", ".join(missing))
        print("  actual: " + output)
        return False
    print(f"PASS {label} ({direction})")
    return True

def main() -> int:
    hb_shape = shutil.which("hb-shape")
    if not hb_shape:
        print("ERROR: hb-shape not found; install HarfBuzz first.", file=sys.stderr)
        return 2
    if not FONT.is_file():
        print(f"ERROR: font not found: {FONT}", file=sys.stderr)
        return 2

    failures = 0
    for label, codepoints, required, forbidden in CASES:
        command = [
            hb_shape, "--language=mn", "--script=Mong", "-u", codepoints, str(FONT)
        ]
        result = subprocess.run(command, text=True, capture_output=True, check=False)
        if result.returncode:
            failures += 1
            print(f"FAIL {label}: hb-shape exited {result.returncode}")
            print(result.stderr.strip())
            continue

        output = result.stdout.strip()
        missing = [name for name in required if name not in output]
        present = [name for name in forbidden if name in output]
        if missing or present:
            failures += 1
            print(f"FAIL {label}")
            if missing:
                print("  missing expected glyph(s): " + ", ".join(missing))
            if present:
                print("  contains regressed glyph(s): " + ", ".join(present))
            print("  actual: " + output)
        else:
            print(f"PASS {label}")

    mvs_failures = 0
    for direction in ("ltr", "ttb"):
        if not check_mvs_direction(hb_shape, direction):
            mvs_failures += 1
    total = len(CASES) + 2
    passed = total - failures - mvs_failures
    print(f"\n{passed}/{total} shaping regression checks passed.")
    return 1 if failures or mvs_failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
