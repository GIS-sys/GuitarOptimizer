# Guitar configuration
TUNING = ['E5', 'B4', 'G4', 'D4', 'A3', 'E3']  # 1st (highest) to 6th (lowest)
FRETS = 15

# Penalty weights
PENALTY_BARRE = 5                   # applied when barre first appears (not for sustained barre)
PENALTY_WIDE_SPAN = 10              # any pair of pressed frets with distance >= 4
PENALTY_MANY_FRETS = 20             # at least 4 different pressed frets
PENALTY_BARRE_MANY_FRETS = 20       # barre AND at least 3 different pressed frets
PENALTY_FRET_CHANGE = 5             # any change in fingering between minitacts
PENALTY_BARRE_CHANGE = 10           # applied when barre changes position
PENALTY_HIGH_FRET_LINEAR = 0.1      # per fret >= 7
PENALTY_HIGH_FRET_QUADRATIC = 0.05  # per fret >= 7

# Audio settings
SAMPLE_RATE = 44100
AMPLITUDE = 0.3
DECAY = 0.005                   # exponential decay per sample

