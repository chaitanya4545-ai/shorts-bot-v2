#!/usr/bin/env python3
"""
generate_hook.py - Smart Hook Generator
Auto-generates context-aware viral hooks from video filenames
Usage: python generate_hook.py "filename"
"""

import sys
import re
import random

if len(sys.argv) < 2:
    print("YOU WON'T BELIEVE THIS")
    sys.exit(0)

name = sys.argv[1].lower()
clean = re.sub(r'[_\-\.]+', ' ', name)

# Extended keyword -> hooks mapping with randomization
keywords_map = {
    "bull": [
        "THIS BULL JUST CHANGED EVERYTHING",
        "YOU WON'T EXPECT WHAT THIS BULL DOES",
        "BULL SAVES THE DAY IN SECONDS",
    ],
    "cow": [
        "THIS COW JUST BROKE THE RULES",
        "NOBODY EXPECTED THIS FROM A COW",
    ],
    "dog": [
        "THIS DOG IS TOO SMART",
        "WAIT TILL YOU SEE THIS DOG",
        "DOGS AREN'T SUPPOSED TO DO THIS",
    ],
    "cat": [
        "CATS AREN'T BUILT FOR THIS",
        "THIS CAT JUST GLITCHED REALITY",
        "YOU'VE NEVER SEEN A CAT DO THIS",
    ],
    "dance": [
        "HER MOVE WILL BREAK THE INTERNET",
        "THE LAST MOVE SOLD IT",
        "JUST WATCH THE FOOTWORK",
    ],
    "girl": [
        "SHE HAD ONE JOB…",
        "YOU WON'T EXPECT HER NEXT MOVE",
    ],
    "save": [
        "SAVED AT THE LAST SECOND",
        "THIS RESCUE MAKES NO SENSE",
        "HOW DID THIS EVEN WORK?",
    ],
    "rescue": [
        "UNREAL RESCUE MOMENT",
        "THIS RESCUE SHOULDN'T BE POSSIBLE",
    ],
    "fight": [
        "DON'T BLINK AT THE END",
        "THIS ESCALATED TOO FAST",
        "NO ONE SAW THAT COMING",
    ],
    "fail": [
        "THIS WENT TERRIBLY WRONG",
        "YOU'LL FEEL THIS FAIL",
        "THIS IS PAINFUL TO WATCH",
    ],
    "car": [
        "THIS CAR SHOULDN'T SURVIVE THIS",
        "WHAT THIS DRIVER DOES IS INSANE",
    ],
    "bike": [
        "BIKES AREN'T MEANT FOR THIS",
        "DON'T TRY THIS WITH A BIKE",
    ],
    "shock": [
        "THE ENDING WILL STAY WITH YOU",
        "NOBODY EXPECTED THIS TURN",
    ],
    "amazing": ["AMAZINGLY UNEXPECTED", "YOU HAVE TO SEE THIS"],
    "crazy": ["THIS IS CRAZY", "ABSOLUTELY CRAZY MOMENT"],
    "insane": ["INSANELY GOOD", "THIS IS INSANE"],
    "unbelievable": ["UNBELIEVABLE MOMENT", "YOU WON'T BELIEVE THIS"],
}

# Find matches
matches = []
for word, hooks in keywords_map.items():
    if word in clean:
        matches.append((word, hooks))

if matches:
    # Pick random hook from matched keyword set
    _, hooks = random.choice(matches)
    print(random.choice(hooks))
    sys.exit(0)

# Fallback – build a generic pattern from words
words = clean.split()
words = [w for w in words if w]

if len(words) >= 2:
    base = f"{words[0].upper()} {words[1].upper()} — WAIT FOR IT"
    print(base[:60])
elif len(words) == 1:
    base = f"{words[0].upper()} — YOU'RE NOT READY"
    print(base[:60])
else:
    print("YOU WON'T BELIEVE THIS")
