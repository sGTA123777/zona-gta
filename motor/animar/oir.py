# Escribe lo que se oye en un audio, sin darle pistas: sirve para cazar palabras mal dichas.
import sys
from faster_whisper import WhisperModel
s, _ = WhisperModel("medium", device="cpu", compute_type="int8").transcribe(sys.argv[1], language="es", beam_size=5)
print(" ".join(x.text for x in s))
