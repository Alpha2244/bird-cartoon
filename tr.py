import subprocess, numpy as np
from faster_whisper import WhisperModel
audio=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","clip.mp3","-f","f32le","-ac","1","-ar","16000","-"],capture_output=True,check=True).stdout,np.float32)
m=WhisperModel("large-v3",device="cpu",compute_type="int8")
seg,info=m.transcribe(audio,language="ps",vad_filter=False,beam_size=5,condition_on_previous_text=False)
with open("words.txt","w",encoding="utf-8") as f:
    for s in seg: print(f"{s.start:.1f}\t{s.end:.1f}\t{s.text.strip()}",file=f,flush=True)
