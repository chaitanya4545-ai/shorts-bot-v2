#!/usr/bin/env python3
"""
Enhanced Hook Generator v2.0
Expanded keyword library with emotional triggers and viral patterns
"""
import sys
import re
import random

# Massive hook pattern library
HOOK_PATTERNS = {
    # Animals
    "dog": [
        "THIS DOG'S REACTION IS PRICELESS",
        "WAIT FOR WHAT THIS DOG DOES",
        "99% OF DOGS CAN'T DO THIS",
        "THIS DOG IS A GENIUS",
        "THE ENDING WITH THIS DOG IS INSANE"
    ],
    "cat": [
        "CATS AREN'T SUPPOSED TO DO THIS",
        "THIS CAT BROKE THE INTERNET",
        "WAIT FOR THE CAT'S REACTION",
        "THIS CAT IS UNREAL",
        "THE MOST INSANE CAT MOMENT EVER"
    ],
    "puppy": [
        "THIS PUPPY WILL MELT YOUR HEART",
        "CUTEST PUPPY MOMENT EVER",
        "WAIT FOR THE PUPPY'S SURPRISE"
    ],
    "bird": [
        "WHAT THIS BIRD DOES IS IMPOSSIBLE",
        "BIRDS CAN DO THIS?!",
        "THE SMARTEST BIRD ON THE INTERNET"
    ],
    
    # Actions - High energy
    "jump": [
        "WAIT FOR THE JUMP AT THE END",
        "THE LANDING WILL SHOCK YOU",
        "NOBODY EXPECTED THIS JUMP",
        "99% CAN'T MAKE THIS JUMP",
        "THE JUMP BROKE PHYSICS"
    ],
    "crash": [
        "YOU WON'T BELIEVE THE IMPACT",
        "THIS CRASH IS UNREAL",
        "WATCH WHAT HAPPENS NEXT",
        "THE CRASH WENT VIRAL FOR A REASON",
        "INSANE CRASH CAUGHT ON CAMERA"
    ],
    "flip": [
        "THE FLIP AT THE END IS PERFECT",
        "WAIT FOR THE IMPOSSIBLE FLIP",
        "99% WILL FAIL THIS FLIP",
        "THE SMOOTHEST FLIP EVER"
    ],
    "save": [
        "THE SAVE AT THE LAST SECOND",
        "NOBODY SAW THIS SAVE COMING",
        "99% COULDN'T MAKE THIS SAVE",
        "THE MOST INSANE SAVE EVER",
        "SAVED AT THE PERFECT MOMENT"
    ],
    "throw": [
        "THE THROW WAS IMPOSSIBLE",
        "WAIT FOR THE PERFECT THROW",
        "THIS THROW BROKE RECORDS"
    ],
    "catch": [
        "THE CATCH OF THE CENTURY",
        "99% WOULD'VE DROPPED THIS",
        "WATCH THE INSANE CATCH"
    ],
    
    # Fails & Mistakes
    "fail": [
        "THIS WENT HORRIBLY WRONG",
        "EPIC FAIL INCOMING",
        "THE WORST MISTAKE EVER",
        "WATCH TILL THE END FOR THE FAIL",
        "THIS FAIL BROKE THE INTERNET"
    ],
    "oops": [
        "BIGGEST OOPS MOMENT EVER",
        "THIS MISTAKE WENT VIRAL",
        "THE OOPS AT THE END IS GOLD"
    ],
    "mistake": [
        "THE MISTAKE NOBODY SAW COMING",
        "THIS MISTAKE CHANGED EVERYTHING",
        "WATCH FOR THE HILARIOUS MISTAKE"
    ],
    
    # Wins & Success
    "win": [
        "THE COMEBACK IS LEGENDARY",
        "IMPOSSIBLE VICTORY",
        "NOBODY SAW THIS COMING",
        "THE GREATEST WIN EVER",
        "99% THOUGHT HE'D LOSE"
    ],
    "score": [
        "THE SCORE WAS UNREAL",
        "WAIT FOR THE IMPOSSIBLE SCORE",
        "THE SMOOTHEST SCORE EVER"
    ],
    "trick": [
        "THE TRICK AT THE END IS INSANE",
        "99% CAN'T DO THIS TRICK",
        "WAIT FOR THE SECRET TRICK",
        "THIS TRICK BROKE THE INTERNET"
    ],
    
    # Dance & Performance
    "dance": [
        "THE MOVES WILL BLOW YOUR MIND",
        "JUST WATCH THE FOOTWORK",
        "THIS DANCE BROKE THE INTERNET",
        "99% CAN'T MOVE LIKE THIS",
        "WAIT FOR THE ENDING MOVE"
    ],
    "move": [
        "THIS MOVE IS IMPOSSIBLE",
        "THE SMOOTHEST MOVE EVER",
        "99% WILL TRY THIS MOVE"
    ],
    "perform": [
        "THE PERFORMANCE OF A LIFETIME",
        "WAIT FOR THE ENDING",
        "THIS PERFORMANCE WENT VIRAL"
    ],
    
    # Mystery & Suspense
    "secret": [
        "THE SECRET REVEALED AT THE END",
        "HIDDEN TRICK EXPOSED",
        "THEY DON'T WANT YOU TO KNOW THIS",
        "THE SECRET NOBODY TALKS ABOUT"
    ],
    "hidden": [
        "WATCH FOR THE HIDDEN MOMENT",
        "THE HIDDEN DETAIL IS INSANE",
        "99% MISSED THE HIDDEN PART"
    ],
    "reveal": [
        "THE REVEAL AT THE END IS SHOCKING",
        "WAIT FOR THE BIG REVEAL",
        "THE REVEAL BROKE THE INTERNET"
    ],
    
    # Emotions
    "funny": [
        "TRY NOT TO LAUGH",
        "THE FUNNIEST MOMENT EVER",
        "WAIT FOR THE HILARIOUS ENDING",
        "99% WILL LAUGH AT THIS"
    ],
    "cute": [
        "THE CUTEST THING EVER",
        "THIS WILL MELT YOUR HEART",
        "TOO CUTE TO HANDLE"
    ],
    "crazy": [
        "THIS IS ABSOLUTELY CRAZY",
        "THE CRAZIEST MOMENT EVER",
        "99% WON'T BELIEVE THIS"
    ],
    "insane": [
        "THIS IS TOO INSANE",
        "THE MOST INSANE MOMENT EVER",
        "ABSOLUTELY UNREAL"
    ],
    
    # Sports
    "goal": [
        "THE GOAL WAS IMPOSSIBLE",
        "99% CAN'T SCORE THIS GOAL",
        "WAIT FOR THE PERFECT GOAL"
    ],
    "dunk": [
        "THE DUNK OF THE YEAR",
        "INSANE DUNK CAUGHT ON CAMERA",
        "99% CAN'T DUNK LIKE THIS"
    ],
    "shot": [
        "THE SHOT WAS PERFECT",
        "IMPOSSIBLE SHOT INCOMING",
        "99% WOULD MISS THIS SHOT"
    ],
    
    # Food
    "cook": [
        "THE COOKING HACK YOU NEED",
        "WAIT FOR THE FINAL RESULT",
        "THIS WILL CHANGE HOW YOU COOK"
    ],
    "food": [
        "THE FOOD LOOKS UNREAL",
        "WAIT TILL YOU SEE THE RESULT",
        "99% WILL TRY THIS RECIPE"
    ],
    "eat": [
        "THE REACTION IS PRICELESS",
        "WAIT FOR THE FIRST BITE",
        "YOU HAVE TO TRY THIS"
    ],
    
    # Tech & Hacks
    "hack": [
        "THIS HACK WILL CHANGE YOUR LIFE",
        "THE HACK NOBODY TALKS ABOUT",
        "99% DON'T KNOW THIS HACK",
        "WAIT FOR THE SECRET HACK"
    ],
    "tip": [
        "THE TIP THAT CHANGES EVERYTHING",
        "99% DON'T KNOW THIS TIP",
        "GAME-CHANGING TIP REVEALED"
    ],
    "fix": [
        "THE EASY FIX YOU NEED",
        "THIS FIX IS GENIUS",
        "WAIT FOR THE SIMPLE SOLUTION"
    ]
}

# Viral formula templates
VIRAL_FORMULAS = [
    "99% CAN'T {action}",
    "WAIT FOR THE {noun}",
    "THE {adjective} {noun} EVER",
    "THIS {verb} BROKE THE INTERNET",
    "NOBODY SAW THIS {noun} COMING",
    "{number}% WILL TRY THIS",
    "THE SECRET {noun} REVEALED"
]

def generate_hook(filename, duration=None):
    """
    Generate engaging hook from filename
    
    Args:
        filename: video filename (without extension)
        duration: optional video duration in seconds
    
    Returns:
        str: Hook text for video
    """
    # Clean filename
    clean_name = re.sub(r'[_\-\.\s]+', ' ', filename.lower())
    
    # Check for keyword matches
    for keyword, hooks in HOOK_PATTERNS.items():
        if keyword in clean_name:
            hook = random.choice(hooks)
            
            # Add timestamp if video is long enough
            if duration and duration > 10 and "{timestamp}" in hook:
                timestamp = int(duration * 0.75)  # 75% through video
                hook = hook.replace("{timestamp}", f"{timestamp}s")
            
            return hook
    
    # Fallback: use viral formula with filename words
    words = [w for w in clean_name.split() if len(w) > 3]
    
    if len(words) >= 2:
        # Try to make something from the filename
        action = words[0].upper()
        noun = words[1].upper()
        
        formula = random.choice([
            f"WAIT FOR THE {noun}",
            f"THE {action} {noun} IS INSANE",
            f"99% CAN'T {action} LIKE THIS",
            f"THIS {noun} BROKE THE INTERNET"
        ])
        return formula
    
    elif len(words) == 1:
        word = words[0].upper()
        return random.choice([
            f"{word} — YOU'RE NOT READY",
            f"THE {word} WILL SHOCK YOU",
            f"99% DON'T KNOW ABOUT {word}",
            f"WAIT FOR THE {word}"
        ])
    
    # Ultimate fallback
    return random.choice([
        "YOU WON'T BELIEVE THIS",
        "WAIT FOR THE ENDING",
        "THIS IS UNREAL",
        "99% WILL BE SHOCKED",
        "WATCH TILL THE END"
    ])

# CLI usage
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 generate_hook.py <filename> [duration]")
        sys.exit(1)
    
    filename = sys.argv[1]
    duration = float(sys.argv[2]) if len(sys.argv) > 2 else None
    
    hook = generate_hook(filename, duration)
    print(hook)
