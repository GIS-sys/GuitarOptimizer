# Guitar Fingering Optimizer

Finds the easiest guitar chord fingerings to play a given melody/bass line described in a custom notation.

## Features

- Parse music files with notes and durations.
- Compute optimal fingerings per tact using dynamic programming and configurable penalty weights.
- Display guitar tabs in a GUI.
- Play the resulting music using synthesized tones.

## Installation

1. Create a virtual environment (optional but recommended):
```bash
python -m venv venv
source venv/bin/activate # Linux/Mac
venv\Scripts\activate # Windows
text
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the GUI:
```bash
python main.py
```

- Click **Load File** to select a `.txt` file in the specified format.
- Click **Optimize** to compute optimal fingerings.
- Click **Play** to listen to the result.

### Input File Format

- Each line represents one tact.
- Multiple parts (e.g., melody and bass) are separated by `|`.
- Each part consists of comma-separated `<note> <duration>` pairs.
- Notes are written as English letter + optional `#` + octave (e.g., `F4`, `C#5`).
- Durations are fractions of a tact, e.g., `1/4`, `1/2`.
- Comments start with `#` or `//` and are ignored.

Example:

```
D4 1/1 | B3 1/1
F4 1/4, F4 1/4, F4 1/4, E4 1/4 | B3 1/2, B3 1/2
```

## Configuration

Edit `config.py` to change guitar tuning, number of frets, or penalty weights.

## Testing

Run unit tests:

```bash
python -m unittest discover tests
```

## How It Works

1. **Parsing**: The input is parsed into tacts and further divided into *minitacts* (the smallest rhythmic unit).
2. **Fingering Generation**: For each minitact, all possible string/fret assignments are generated.
3. **Dynamic Programming**: The algorithm finds the sequence of fingerings that minimizes a weighted penalty function considering chord difficulty and transitions.
4. **GUI & Playback**: Results are displayed as tabs and synthesized audio is played.

## License

MIT

