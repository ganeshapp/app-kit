#!/usr/bin/env python3
"""Verify colour contrast.

Two modes:

  python3 tool/check_contrast.py
      Check every accent in palette.py, in both modes. Run after changing a
      colour in the kit.

  python3 tool/check_contrast.py lib/core/theme/app_theme.dart
      Parse a real app's theme and check what it actually ships, which catches
      an app that has drifted from the kit or hand-edited a value. Wire it into
      CI:

          - run: python3 tool/check_contrast.py lib/core/theme/app_theme.dart

Exits non-zero on any failure, and also on a theme it cannot confidently
parse - silently checking a scheme that does not exist would be worse than not
checking at all.
"""
import re
import sys

from palette import ACCENTS, REQUIRED_PAIRS, contrast, scheme

GREEN, RED, YELLOW, DIM, RESET = (
    '\033[32m', '\033[31m', '\033[33m', '\033[2m', '\033[0m')


def grade(ratio):
    if ratio >= 7:
        return 'AAA'
    if ratio >= 4.5:
        return 'AA'
    if ratio >= 3:
        return '3:1'
    return 'FAIL'


def check(name, colours):
    failures = []
    print(f"\n  {name}")
    checked = 0
    for fg, bg, minimum, what in REQUIRED_PAIRS:
        if fg not in colours or bg not in colours:
            continue
        checked += 1
        ratio = contrast(colours[fg], colours[bg])
        ok = ratio >= minimum
        mark = f"{GREEN}ok {RESET}" if ok else f"{RED}BAD{RESET}"
        print(f"    {mark} {fg} on {bg}".ljust(58)
              + f"{ratio:5.2f}:1  {grade(ratio):<4} {DIM}{what}{RESET}")
        if not ok:
            failures.append(
                f"{name}: {fg} on {bg} = {ratio:.2f}:1 (needs {minimum})")
    if checked == 0:
        failures.append(f"{name}: no checkable pairs found")
    return failures


def _colours_in(block):
    return {role: '#' + argb[2:].upper() for role, argb in
            re.findall(r'(\w+)\s*:\s*Color\(0x([0-9A-Fa-f]{8})\)', block)}


def parse_dart(source):
    """Return {scheme_name: {role: hex}} for a theme file.

    Understands two shapes:

      1. The app-kit template - six `_<accent>Dark/_<accent>Light`
         `_AccentColours` constants plus one `_scheme()` holding the shared
         neutrals. Each accent is checked against the neutrals separately.

      2. A hand-written theme with literal `_darkScheme` / `_lightScheme`
         ColorScheme constants.

    Returns {} when it recognises neither, so the caller can fail loudly rather
    than validating a scheme nobody ships.
    """
    schemes = {}

    # AppColors lives outside the ColorScheme in both shapes.
    extras = {}
    for mode in ('dark', 'light'):
        found = re.search(
            rf'static const {mode}\s*=\s*AppColors\((.*?)\);', source, re.S)
        extras[mode] = _colours_in(found.group(1)) if found else {}

    # -- shape 1: the template -------------------------------------------
    accents = {}
    for name, mode, block in re.findall(
            r'static const _(\w+?)(Dark|Light)\s*=\s*_AccentColours\((.*?)\);',
            source, re.S):
        accents.setdefault(name, {})[mode.lower()] = _colours_in(block)

    if accents:
        # The two ColorScheme literals inside _scheme(): dark first, light
        # second, matching the ternary the generator writes.
        blocks = re.findall(r'ColorScheme\((.*?)\n\s*\)', source, re.S)
        if len(blocks) >= 2:
            neutrals = {'dark': _colours_in(blocks[0]),
                        'light': _colours_in(blocks[1])}
            for name in sorted(accents):
                for mode in ('dark', 'light'):
                    if mode not in accents[name]:
                        continue
                    merged = dict(neutrals[mode])
                    merged.update(extras[mode])
                    merged.update(accents[name][mode])
                    schemes[f'{name} / {mode}'] = merged
            return schemes

    # -- shape 2: literal schemes ----------------------------------------
    for mode in ('dark', 'light'):
        found = re.search(
            rf'_{mode}Scheme\s*=\s*ColorScheme\((.*?)\n\s*\);', source, re.S)
        if found:
            merged = _colours_in(found.group(1))
            merged.update(extras[mode])
            schemes[mode] = merged

    return schemes


def main():
    failures = []

    if len(sys.argv) > 1:
        path = sys.argv[1]
        print(f"Checking {path}")
        source = open(path, encoding='utf-8').read()
        schemes = parse_dart(source)
        if not schemes:
            print(f"\n{RED}Could not identify a ColorScheme in {path}.{RESET}")
            print(f"{YELLOW}Refusing to guess - a merged light/dark mash-up "
                  f"would pass and mean nothing.{RESET}")
            print("Expected either the app-kit template's _AccentColours "
                  "constants, or literal _darkScheme / _lightScheme.")
            return 1
        for name, colours in schemes.items():
            failures += check(name, colours)
    else:
        print("Checking every accent in palette.py")
        for accent in sorted(ACCENTS):
            for mode in ('dark', 'light'):
                failures += check(f"{accent} / {mode}", scheme(accent, mode))

    print()
    if failures:
        print(f"{RED}{len(failures)} failure(s):{RESET}")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"{GREEN}All pairs pass.{RESET}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
