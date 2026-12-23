#!/usr/bin/env python3
"""Reject sound effects that viewers hear as phone or app notifications, and warn when effects are too dense.
Usage: check_sfx.py SHOTS.json     Exit 1 on a banned effect; density is only a warning."""
import json
import sys
from pathlib import Path

BANNED = {
    'pop': 'UI pop', 'blip': 'data beep', 'counter': 'rapid data beeps', 'ding': 'bell ding',
    'shimmer': 'rising chime', 'fly': 'insect buzz',
}
MAX_PER_MINUTE = 10


def check(shots, duration):
    """Return (errors, warnings) for a list of shots as written to shots.json."""
    cues = [(s['id'], s['start'] + c['at'], c['name']) for s in shots for c in s.get('sfx', [])]
    errors = [f"{sid} at {at:.1f}s: '{name}' ({BANNED[name]})" for sid, at, name in cues if name in BANNED]
    rate = len(cues) / (duration / 60) if duration else 0
    warnings = [f'{len(cues)} effects, {rate:.0f} per minute (aim for {MAX_PER_MINUTE} or fewer)'] if rate > MAX_PER_MINUTE else []
    return errors, warnings


def main(path):
    d = json.loads(Path(path).read_text())
    errors, warnings = check(d['shots'], d['duration'])
    for w in warnings: print('WARNING', w)
    if errors:
        print('NOTIFICATION-LIKE EFFECTS, remove them or use a sound the scene really makes:')
        for e in errors: print(' ', e)
        return 1
    print('sfx ok')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
