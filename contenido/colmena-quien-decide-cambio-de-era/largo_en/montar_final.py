"""Une el cold open del piloto + c1..c7. Iguala el volumen de cada tramo (ganancia a -14 LUFS) y pasa un loudnorm final de 2 pasadas."""
import subprocess, re, json, os
# COLMENA_ES=1 (correr desde ../largo_es): versión con narrador en español
ES = os.environ.get("COLMENA_ES") == "1"
first = ("build/video_piloto_es.mp4", "build/mix_c0.wav") if ES else ("../piloto_en/video_piloto.mp4", "../piloto_en/mix.wav")
OUT = "build/estacas_rojas_narrador_ES.mp4" if ES else "build/estacas_rojas_EN_subES_completo.mp4"
segs = [first] + [(f"build/sec_c{i}.mp4", f"build/mix_c{i}.wav") for i in range(1, 8)]
def lufs(p):
    o = subprocess.run(["ffmpeg", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
parts = []
for i, (v, a) in enumerate(segs):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v], capture_output=True, text=True).stdout)
    g = -14 - lufs(a)
    out = f"build/seg_{i}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-af", f"volume={g:.2f}dB,apad", "-t", f"{dur:.3f}", "-ar", "48000", "-ac", "2", out], check=True)
    parts.append((v, out)); print(i, round(dur, 2), round(g, 1))
open("build/lista_v.txt", "w").write("".join(f"file '{'../' + v if v.startswith('..') else v.split('/')[-1]}'\n" for v, _ in parts))
open("build/lista_a.txt", "w").write("".join(f"file '{a.split('/')[-1]}'\n" for _, a in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "build/lista_a.txt", "-c", "copy", "build/audio_total.wav"], check=True)
m = subprocess.run(["ffmpeg", "-i", "build/audio_total.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex("{"):m.rindex("}") + 1])
ln = f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "build/lista_v.txt", "-i", "build/audio_total.wav",
                "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-af", ln, "-ar", "48000",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], check=True)
print("listo")
