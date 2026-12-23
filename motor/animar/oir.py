# Escribe lo que se oye en un audio, sin darle pistas: sirve para cazar palabras mal dichas.
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ar", "16000", "-ac", "1", "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
s, _ = WhisperModel("medium", device="cpu", compute_type="int8").transcribe(a, language="es", beam_size=5)
print(" ".join(x.text for x in s))
