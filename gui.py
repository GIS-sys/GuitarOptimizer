import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import threading
import numpy as np
import sounddevice as sd
from fractions import Fraction
import os

from parser import parse_file
from guitar_model import Guitar
from optimizer import optimize_tact
import config
from music_utils import midi_to_freq

class GuitarOptimizerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Guitar Fingering Optimizer")
        self.guitar = Guitar()
        self.tacts = None
        self.results = None  # list of (sequence, penalty) per tact
        self.stop_playback = True  # flag to interrupt audio

        # UI elements
        frame = tk.Frame(root, padx=10, pady=10)
        frame.pack(fill=tk.BOTH, expand=True)

        btn_frame = tk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=5)
        tk.Button(btn_frame, text="Load File", command=self.load_file).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Optimize", command=self.optimize).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Play", command=self.play).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Stop", command=self.stop).pack(side=tk.LEFT, padx=5)

        self.status_label = tk.Label(frame, text="No file loaded", anchor='w')
        self.status_label.pack(fill=tk.X, pady=5)

        self.tabs_text = scrolledtext.ScrolledText(frame, width=80, height=20, font=('Courier', 10))
        self.tabs_text.pack(fill=tk.BOTH, expand=True)

        example_path = "./songs/example.txt"
        if os.path.exists(example_path):
            self.tacts = parse_file(example_path)
            self.status_label.config(text=f"Loaded {len(self.tacts)} tacts from {example_path}")
            self.root.after(100, self.optimize)  # slight delay to let GUI render

    def load_file(self):
        filename = filedialog.askopenfilename(initialdir="./songs", filetypes=[("Music files", "*.txt"), ("All files", "*.*")])
        if not filename:
            return
        try:
            self.tacts = parse_file(filename)
            self.status_label.config(text=f"Loaded {len(self.tacts)} tacts from {filename}")
            self.results = None
            self.tabs_text.delete(1.0, tk.END)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to parse file: {e}")

    def optimize(self):
        if not self.tacts:
            messagebox.showwarning("No file", "Please load a file first.")
            return
        self.status_label.config(text="Optimizing...")
        self.root.update()
        try:
            results = []
            total_pen = 0
            for i, minitacts in enumerate(self.tacts):
                seq, pen = optimize_tact(self.guitar, minitacts)
                if not seq:
                    messagebox.showerror("Error", f"Tact {i+1} cannot be played with current constraints.")
                    self.status_label.config(text="Optimization failed.")
                    return
                results.append((seq, pen))
                total_pen += pen
            self.results = results
            self.status_label.config(text=f"Optimization complete. Total penalty: {total_pen}")
            self.display_tabs()
        except Exception as e:
            messagebox.showerror("Error", f"Optimization error: {e}")
            self.status_label.config(text="Optimization failed.")

    def display_tabs(self):
        """Display fingerings as guitar tabs."""
        self.tabs_text.delete(1.0, tk.END)
        if not self.results:
            return
        # For each tact, show string lines with fret numbers per minitact
        string_names = ['E (1)', 'B (2)', 'G (3)', 'D (4)', 'A (5)', 'E (6)']
        for tact_idx, (seq, pen) in enumerate(self.results):
            self.tabs_text.insert(tk.END, f"Tact {tact_idx+1} (penalty {pen}):\n")
            # Prepare columns
            num_minitacts = len(seq)
            col_width = 4
            # Header with minitact numbers
            header = "    " + "".join(f"{i:^{col_width}}" for i in range(1, num_minitacts+1))
            self.tabs_text.insert(tk.END, header + "\n")
            # For each string
            for s in range(6):
                line = f"{string_names[s]:6}"
                for f in seq:
                    fret = f.frets[s]
                    if fret == -1:
                        line += " -- "
                    else:
                        line += f"{fret:^4}"
                self.tabs_text.insert(tk.END, line + "\n")
            self.tabs_text.insert(tk.END, "\n")
        self.tabs_text.insert(tk.END, "Legend: -- = not played, number = fret (0=open)\n")

    def play(self):
        if not self.results:
            messagebox.showwarning("No results", "Please optimize first.")
            return
        # Generate audio in a separate thread to avoid freezing GUI
        threading.Thread(target=self._play_audio, daemon=True).start()

    def stop(self):
        self.stop_playback = True

    def _play_audio(self):
        self.stop_playback = False
        try:
            sample_rate = config.SAMPLE_RATE
            
            audio_pieces = []
            for tact_idx, (seq, _) in enumerate(self.results):
                num_minitacts = len(self.tacts[tact_idx])
                minitact_duration = config.TACT_DURATION / num_minitacts
                samples_per_minitact = int(sample_rate * minitact_duration)
                
                for mt_idx, fingering in enumerate(seq):
                    notes = self.tacts[tact_idx][mt_idx]
                    if not notes:
                        wave = np.zeros(samples_per_minitact)
                    else:
                        wave = np.zeros(samples_per_minitact)
                        t = np.linspace(0, minitact_duration, samples_per_minitact, endpoint=False)
                        for midi in notes:
                            freq = midi_to_freq(midi)
                            # Gentle attack and release envelope
                            attack_samples = int(0.02 * sample_rate)  # 20ms attack
                            release_samples = int(0.05 * sample_rate)  # 50ms release
                            sustain_level = 0.7
                            
                            env = np.ones(samples_per_minitact) * sustain_level
                            if attack_samples > 0 and attack_samples < samples_per_minitact:
                                env[:attack_samples] = np.linspace(0, 1, attack_samples)
                            if release_samples > 0 and release_samples < samples_per_minitact:
                                env[-release_samples:] = np.linspace(sustain_level, 0, release_samples)
                            
                            note_wave = config.AMPLITUDE * env * np.sin(2 * np.pi * freq * t)
                            wave += note_wave
                        
                        # Normalize to avoid clipping
                        max_val = np.max(np.abs(wave))
                        if max_val > 1.0:
                            wave = wave / max_val * 0.9
                    audio_pieces.append(wave)
                    
            if audio_pieces:
                full_audio = np.concatenate(audio_pieces)
                sd.play(full_audio, sample_rate, blocking=False)
                while sd.get_stream().active and not self.stop_playback:
                    sd.sleep(100)
                if self.stop_playback:
                    sd.stop()
        except Exception as e:
            messagebox.showerror("Playback Error", str(e))

def run_gui():
    root = tk.Tk()
    app = GuitarOptimizerGUI(root)
    root.mainloop()

