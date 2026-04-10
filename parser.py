import re
from fractions import Fraction
from typing import List, Tuple, Optional
from music_utils import note_to_midi

def parse_duration(dur_str: str) -> Fraction:
    """Convert '1/4' to Fraction(1,4)."""
    num, den = map(int, dur_str.split('/'))
    return Fraction(num, den)

def clean_line(line: str) -> str:
    """Remove comments (starting with //) and strip."""
    # Remove everything after # or //
    line = re.split(r'//', line)[0]
    return line.strip()

def parse_tact_line(line: str) -> Tuple[List[List[Tuple[int, Fraction]]], Fraction]:
    """
    Parse a tact line.
    Returns:
      - parts_notes: list of parts, each part is list of (midi_note, duration)
      - step: the smallest time unit (Fraction) for this tact
    """
    line = clean_line(line)
    if not line:
        return None, None
    parts = line.split('|')
    parts_notes = []
    all_durations = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        note_pairs = part.split(',')
        part_notes = []
        for pair in note_pairs:
            pair = pair.strip()
            if not pair:
                continue
            # split into note and duration (last token is duration, rest is note)
            tokens = pair.split()
            if len(tokens) < 2:
                raise ValueError(f"Invalid note-duration pair: {pair}")
            note_str = ' '.join(tokens[:-1])
            dur_str = tokens[-1]
            if note_str == "-":
                midi = None
            else:
                midi = note_to_midi(note_str)
            dur = parse_duration(dur_str)
            part_notes.append((midi, dur))
            all_durations.append(dur)
        parts_notes.append(part_notes)
    # Compute min step as 1 / LCM of denominators
    if not all_durations:
        return None, None
    denoms = [d.denominator for d in all_durations]
    lcm = denoms[0]
    for d in denoms[1:]:
        lcm = lcm * d // gcd(lcm, d)
    step = Fraction(1, lcm)
    return parts_notes, step

def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def expand_to_minitacts(parts_notes: List[List[Tuple[int, Fraction]]], step: Fraction) -> List[List[int]]:
    """
    Convert parts with durations into a list of minitacts, each containing MIDI notes active.
    Returns list of lists (one per minitact) of MIDI notes (no Nones).
    """
    tact_duration = Fraction(1, 1)
    num_minitacts = int(tact_duration / step)
    # For each part, create a timeline of (start, end, midi)
    timelines = []
    for part in parts_notes:
        timeline = []
        current_time = Fraction(0, 1)
        for midi, dur in part:
            end_time = current_time + dur
            timeline.append((current_time, end_time, midi))
            current_time = end_time
        timelines.append(timeline)
    # Build minitacts
    minitacts = []
    for i in range(num_minitacts):
        t_start = i * step
        t_end = t_start + step
        notes = []
        for timeline in timelines:
            for start, end, midi in timeline:
                # Check overlap (note sounds during this minitact if interval overlaps)
                if start < t_end and end > t_start:
                    if midi is not None:
                        notes.append(midi)
                    break  # at most one note per part active at a time
        minitacts.append(notes)
    return minitacts

def parse_file(filename: str) -> List[List[List[int]]]:
    """
    Parse entire file.
    Returns list of tacts, each tact is list of minitact note lists.
    """
    tacts = []
    with open(filename, 'r') as f:
        for line in f:
            parts_notes, step = parse_tact_line(line)
            if parts_notes is None:
                continue
            minitacts = expand_to_minitacts(parts_notes, step)
            tacts.append(minitacts)
    return tacts

