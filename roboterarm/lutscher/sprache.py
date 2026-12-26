"""Sprache, komplett lokal: Piper spricht, faster-whisper hoert zu.

    python sprache.py erzeuge      alle festen Saetze einmal als WAV nach stimme/ schreiben
    python sprache.py pruefe       versteht Whisper typische Kinderantworten? (von Piper gesprochen)
"""
import os
import sys
import urllib.request
import wave

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
STIMME = os.path.join(HIER, "modelle", "de_DE-thorsten-medium.onnx")
QUELLE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/de/de_DE/thorsten/medium/de_DE-thorsten-medium.onnx"
RATE = 16000


def piper():
    from piper_tts import PiperVoice
    for e in ("", ".json"):
        if not os.path.exists(STIMME + e):
            os.makedirs(os.path.dirname(STIMME), exist_ok=True)
            urllib.request.urlretrieve(QUELLE + e, STIMME + e)
    return PiperVoice.load(STIMME)


def sprich(stimme, text, pfad, tempo=1.0, hoch=1.0):
    """hoch > 1: hoehere Stimme (schneller abgespielt, dafuer langsamer gesprochen)."""
    from piper_tts import SynthesisConfig
    ton = b"".join(c.audio_int16_bytes for c in stimme.synthesize(text, SynthesisConfig(length_scale=tempo * hoch)))
    with wave.open(pfad, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(int(stimme.config.sample_rate * hoch))
        f.writeframes(ton)


class Ohr:
    """Hoert ueber das Mikrofon. Es wird nichts aufgezeichnet, der Ton liegt nur kurz im Arbeitsspeicher."""

    def __init__(self, modell="small", geraet="cuda"):
        from faster_whisper import WhisperModel
        self.m = WhisperModel(modell, device=geraet, compute_type="float16" if geraet == "cuda" else "int8")

    def verstehe(self, ton):
        teile, _ = self.m.transcribe(ton, language="de", beam_size=3, vad_filter=True, initial_prompt="Kind spricht mit Roboter Lolli über Lutscher.")
        return " ".join(t.text.strip() for t in teile if t.no_speech_prob < .6).strip() or None

    def hoere(self, sek):
        import sounddevice as sd
        ton = sd.rec(int(max(sek, 1.5) * RATE), samplerate=RATE, channels=1, dtype="float32")
        sd.wait()
        ton = ton[:, 0]
        return self.verstehe(ton) if np.sqrt((ton**2).mean()) > .008 else None


def main():
    from verhalten import TEXTE, deute
    os.makedirs(f"{HIER}/stimme", exist_ok=True)
    st = piper()
    if sys.argv[1] == "erzeuge":
        for k, t in TEXTE.items():
            sprich(st, t, f"{HIER}/stimme/{k}.wav", 1.0, 1.12)
        for k, t in (("kind_danke", "Danke!"),):
            sprich(st, t, f"{HIER}/stimme/{k}.wav", 1.0, 1.45)
        return
    ohr, gut = Ohr("small", "cpu" if "cpu" in sys.argv else "cuda"), 0
    faelle = [("Ja bitte!", "JA"), ("Oh ja, gerne!", "JA"), ("Nein danke.", "NEIN"), ("Nö, will ich nicht.", "NEIN"), ("Wer bist du denn?", "wer"),
              ("Wie geht es dir?", "wie"), ("Kann ich noch einen haben?", "mehr"), ("Ich heiße Emma.", "name"), ("Dankeschön!", "bitte"), ("Guck mal, ein Hund!", None)]
    for t, soll in faelle:
        sprich(st, t, "/tmp/k.wav", 1.0, 1.4)
        w = wave.open("/tmp/k.wav")
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
        a = np.interp(np.arange(0, len(a) / w.getframerate(), 1 / RATE), np.arange(len(a)) / w.getframerate(), a).astype(np.float32)
        h = ohr.verstehe(np.r_[np.zeros(RATE // 2, np.float32), a, np.zeros(RATE // 2, np.float32)])
        d = deute(h)
        gut += d == soll
        print(f"{'ok ' if d == soll else 'FALSCH'} gesagt „{t}“, gehört „{h}“ -> {d}")
    print(f"{gut}/{len(faelle)} richtig")


if __name__ == "__main__":
    main()
