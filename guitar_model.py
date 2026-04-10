from typing import List, Tuple, Optional, Set
import config
from music_utils import note_to_midi

class Guitar:
    def __init__(self):
        self.tuning_midi = [note_to_midi(n) for n in config.TUNING]  # 0=high E, 5=low E
        self.frets = config.FRETS

    def get_possibilities(self, target_midi: int) -> List[Tuple[int, int]]:
        """Return list of (string_index, fret) that produce the given MIDI note.
           string_index: 0=1st string (highest), 5=6th string (lowest)."""
        possibilities = []
        for s, open_midi in enumerate(self.tuning_midi):
            # open string
            if open_midi == target_midi:
                possibilities.append((s, 0))
            # frets 1..FRETS
            for fret in range(1, self.frets + 1):
                if open_midi + fret == target_midi:
                    possibilities.append((s, fret))
        return possibilities

class Fingering:
    """Represents a chord fingering for a single minitact."""
    def __init__(self, frets: List[int]):
        """
        frets: list of 6 integers, one per string (0=open, 1..FRETS=pressed, -1=unused).
        """
        self.frets = tuple(frets)  # make hashable
        self._compute_properties()

    def _compute_properties(self):
        self.pressed_frets = [f for f in self.frets if f > 0]
        self.distinct_pressed = set(self.pressed_frets)
        self.has_barre = any(self.pressed_frets.count(f) >= 2 for f in self.distinct_pressed)
        if self.has_barre:
            # barre fret is the one that appears at least twice (smallest if multiple)
            barre_candidates = [f for f in self.distinct_pressed if self.pressed_frets.count(f) >= 2]
            self.barre_fret = min(barre_candidates) if barre_candidates else None
        else:
            self.barre_fret = None

    def __eq__(self, other):
        return self.frets == other.frets

    def __hash__(self):
        return hash(self.frets)

def intrinsic_penalty(fingering: Fingering) -> int:
    """Calculate penalty for a single fingering."""
    penalty = 0

    # Wide span
    pressed = fingering.pressed_frets
    for i in range(len(pressed)):
        for j in range(i+1, len(pressed)):
            if abs(pressed[i] - pressed[j]) >= 4:
                penalty += config.PENALTY_WIDE_SPAN
                break  # penalty applied once per minitact?
        else:
            continue
        break

    # High frets - changed to quadratic penalty
    for f in pressed:
        if f > 0:  # only penalize pressed frets, not open strings
            penalty += int(config.PENALTY_HIGH_FRET_QUADRATIC * f * f + config.PENALTY_HIGH_FRET_LINEAR * f)

    # Many different frets
    if len(fingering.distinct_pressed) >= 4:
        penalty += config.PENALTY_MANY_FRETS

    # Barre + many frets
    if fingering.has_barre and len(fingering.distinct_pressed) >= 3:
        penalty += config.PENALTY_BARRE_MANY_FRETS

    return penalty

def transition_penalty(prev: Optional[Fingering], curr: Fingering) -> int:
    """Penalty for moving from prev fingering to curr."""
    penalty = 0
    if prev is None:
        # First minitact: barre penalty applies here if present
        if curr.has_barre:
            penalty += config.PENALTY_BARRE
        return penalty
    # Fret change (any difference in frets)
    if prev.frets != curr.frets:
        penalty += config.PENALTY_FRET_CHANGE
    # Barre change: penalize only if barre appears or changes
    if curr.has_barre:
        if not prev.has_barre:
            # Barre newly appeared
            penalty += config.PENALTY_BARRE
        elif prev.barre_fret != curr.barre_fret:
            # Barre changed position
            penalty += config.PENALTY_BARRE_CHANGE
    return penalty

