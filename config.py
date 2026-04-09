# Guitar configuration
TUNING = ['E5', 'B4', 'G4', 'D4', 'A3', 'E3']  # 1st (highest) to 6th (lowest)
FRETS = 15

# Penalty weights
PENALTY_BARRE = 5
PENALTY_WIDE_SPAN = 10          # any pair of pressed frets with distance >= 4
PENALTY_HIGH_FRET = 2           # per fret >= 7
PENALTY_MANY_FRETS = 20         # at least 4 different pressed frets
PENALTY_BARRE_MANY_FRETS = 20   # barre AND at least 3 different pressed frets
PENALTY_FRET_CHANGE = 5         # any change in fingering between minitacts
PENALTY_BARRE_CHANGE = 10       # barre position changes

# Audio settings
SAMPLE_RATE = 44100
AMPLITUDE = 0.3
DECAY = 0.005                   # exponential decay per sample

