import numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro("kokoro-v1.0.onnx","voices-v1.0.bin")
L=dict(recto="Continúe recto.",recal="Recalculando ruta.",derecha="En cien metros, gire a la derecha.",paso="Ceda el paso.",atajo="Tome el atajo.",senales="Siga las señales.",fin="Ha llegado a su destino.")
for n,t in L.items():
    a,sr=k.create(t,voice="ef_dora",speed=1.08,lang="es-419");i=np.where(np.abs(a)>.01)[0];a=a[max(i[0]-200,0):i[-1]+1200];sf.write(f"/home/claude/s109/vo_{n}.wav",a,sr);print(n,round(len(a)/sr,2))
a,sr=k.create("Recalculando.",voice="ef_dora",speed=1.1,lang="es-419");i=np.where(np.abs(a)>.01)[0];a=a[max(i[0]-200,0):i[-1]+1000];sf.write("/home/claude/s109/vo_recal2.wav",a,sr);print("recal2",len(a)/sr)
