from typing import List, Tuple, Optional, Dict
from guitar_model import Guitar, Fingering, intrinsic_penalty, transition_penalty
import config

class DPState:
    def __init__(self, fingering: Fingering, intrinsic_pen: int, cum_pen: int, prev_idx: Optional[int]):
        self.fingering = fingering
        self.intrinsic_pen = intrinsic_pen
        self.cum_pen = cum_pen
        self.prev_idx = prev_idx

def generate_fingerings(guitar: Guitar, target_notes: List[int]) -> List[Fingering]:
    """
    Generate all possible fingerings that produce the given list of target notes.
    Each target note must be assigned to a distinct string.
    Returns list of Fingering objects.
    """
    if not target_notes:
        # No notes to play: all strings unused
        return [Fingering([-1]*6)]

    # For each target note, list possible (string, fret) pairs
    note_options = [guitar.get_possibilities(note) for note in target_notes]
    # Filter out notes with no options
    for i, opts in enumerate(note_options):
        if not opts:
            # This note cannot be played; return empty list (impossible)
            return []

    # Backtracking to assign each note to a distinct string
    assignments = []  # list of list of (string, fret) per note

    def backtrack(idx, used_strings, current_assignment):
        if idx == len(target_notes):
            assignments.append(current_assignment.copy())
            return
        for s, fret in note_options[idx]:
            if s not in used_strings:
                used_strings.add(s)
                current_assignment.append((s, fret))
                backtrack(idx+1, used_strings, current_assignment)
                current_assignment.pop()
                used_strings.remove(s)

    backtrack(0, set(), [])

    # Convert assignments to Fingering objects
    fingerings = []
    for assign in assignments:
        frets = [-1] * 6
        for s, fret in assign:
            frets[s] = fret
        fingerings.append(Fingering(frets))
    return fingerings

def optimize_tact(guitar: Guitar, minitact_notes: List[List[int]]) -> Tuple[List[Fingering], int]:
    """
    Run DP to find optimal sequence of fingerings for a tact.
    Returns (list of fingerings per minitact, total penalty).
    If impossible, returns ([], float('inf')).
    """
    if not minitact_notes:
        return [], 0

    # DP states per minitact
    dp_layers = []  # list of list of DPState

    for t, notes in enumerate(minitact_notes):
        candidates = generate_fingerings(guitar, notes)
        if not candidates:
            # No possible fingering for this minitact
            return [], float('inf')
        layer = []
        for f in candidates:
            intrinsic = intrinsic_penalty(f)
            if t == 0:
                cum = intrinsic
                prev_idx = None
            else:
                best_prev_pen = float('inf')
                best_prev_idx = None
                for prev_idx, prev_state in enumerate(dp_layers[t-1]):
                    trans = transition_penalty(prev_state.fingering, f)
                    total = prev_state.cum_pen + trans + intrinsic
                    if total < best_prev_pen:
                        best_prev_pen = total
                        best_prev_idx = prev_idx
                cum = best_prev_pen
                prev_idx = best_prev_idx
            layer.append(DPState(f, intrinsic, cum, prev_idx))
        dp_layers.append(layer)

    # Find best final state
    last_layer = dp_layers[-1]
    best_idx = min(range(len(last_layer)), key=lambda i: last_layer[i].cum_pen)
    best_state = last_layer[best_idx]
    total_penalty = best_state.cum_pen

    # Backtrack
    sequence = []
    cur_idx = best_idx
    for layer_idx in range(len(dp_layers)-1, -1, -1):
        state = dp_layers[layer_idx][cur_idx]
        sequence.append(state.fingering)
        cur_idx = state.prev_idx
    sequence.reverse()
    return sequence, total_penalty

