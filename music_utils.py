import re

NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

def note_to_midi(note_str: str) -> int:
    """Convert note string like 'A4' or 'F#3' to MIDI number (C4=60)."""
    match = re.match(r'^([A-G])(#?)(\d+)$', note_str)
    if not match:
        raise ValueError(f"Invalid note format: {note_str}")
    letter, accidental, octave = match.groups()
    octave = int(octave)
    semitone = NOTE_NAMES.index(letter + accidental)
    return (octave + 1) * 12 + semitone  # C0 = 12 in MIDI standard, C4 = 60

def midi_to_freq(midi: int) -> float:
    """Convert MIDI note number to frequency (A4=440Hz)."""
    return 440.0 * (2 ** ((midi - 69) / 12.0))

