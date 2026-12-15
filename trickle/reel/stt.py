import sys, glob, json, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cpu", compute_type="int8")
out = {}
for f in sorted(glob.glob(sys.argv[1] + "/*.m4a")):
    a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','s16le','-ac','1','-ar','16000','-'],capture_output=True).stdout, np.int16).astype(np.float32)/32768
    segs, _ = m.transcribe(a, language="ja", word_timestamps=True, vad_filter=False)
    segs = list(segs)
    out[f] = [{"s": s.start, "e": s.end, "t": s.text, "w": [(w.start, w.end, w.word) for w in s.words]} for s in segs]
    print(f.split('/')[-1], "|", "".join(s.text for s in segs), flush=True)
json.dump(out, open("stt.json", "w"), ensure_ascii=False)
