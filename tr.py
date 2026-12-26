from faster_whisper import WhisperModel
m=WhisperModel("large-v3",device="cpu",compute_type="int8")
seg,info=m.transcribe("clip.mp3",language="ps",vad_filter=False,beam_size=5,condition_on_previous_text=False)
with open("words.txt","w",encoding="utf-8") as f:
    for s in seg: print(f"{s.start:.1f}\t{s.end:.1f}\t{s.text.strip()}",file=f,flush=True)
