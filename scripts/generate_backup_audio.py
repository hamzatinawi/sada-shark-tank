"""
Sada (صدى) Voice Cloning & Offline Backup Audio Generator.

Usage:
  1. Starter offline/local backup audio (no API key required):
     python scripts/generate_backup_audio.py

  2. Clone Hamza's voice from voice_samples/hamza.* (requires ELEVENLABS_API_KEY in .env):
     python scripts/generate_backup_audio.py --clone

  3. Generate backup audio using Hamza's cloned ElevenLabs voice (requires ELEVENLABS_API_KEY & ELEVENLABS_VOICE_ID):
     python scripts/generate_backup_audio.py
"""

from __future__ import annotations

import argparse
import asyncio
import math
import os
import struct
import sys
import wave
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
VOICE_SAMPLES_DIR = ROOT_DIR / "voice_samples"
OUTPUT_DIR = ROOT_DIR / "frontend" / "public" / "backup-audio"
ELEVENLABS_BASE_URL = "https://api.elevenlabs.io/v1"

load_dotenv(ROOT_DIR / ".env")
load_dotenv(ROOT_DIR / "backend" / ".env", override=True)

CLIPS = [
    {
        "filename": "before_robotic.mp3",
        "text": "يا ابني أنا بحبك وما تخافش عليا",
        "robotic": True,
    },
    {
        "filename": "after_restored.mp3",
        "text": "يا ابني أنا بحبك وما تخافش عليا",
        "robotic": False,
    },
    {
        "filename": "judge_demo.mp3",
        "text": "أهلاً بيكم في شارك تانك، أنا صوت حمزة الحقيقي مع صدى",
        "robotic": False,
    },
    {
        "filename": "phrase_water.mp3",
        "text": "عايز مية",
        "robotic": False,
    },
    {
        "filename": "phrase_doctor.mp3",
        "text": "نادي الدكتور",
        "robotic": False,
    },
    {
        "filename": "phrase_ok.mp3",
        "text": "أنا كويس، ما تخافوش",
        "robotic": False,
    },
    {
        "filename": "phrase_thanks.mp3",
        "text": "شكراً لحضراتكم",
        "robotic": False,
    },
]


def find_hamza_sample() -> Path | None:
    if not VOICE_SAMPLES_DIR.exists():
        return None
    for ext in (".mp3", ".ogg", ".wav", ".m4a"):
        candidate = VOICE_SAMPLES_DIR / f"hamza{ext}"
        if candidate.exists():
            return candidate
    for item in sorted(VOICE_SAMPLES_DIR.iterdir()):
        if item.is_file() and item.suffix.lower() in (".mp3", ".ogg", ".wav", ".m4a"):
            return item
    return None


def clone_hamza_voice(api_key: str) -> None:
    sample_path = find_hamza_sample()
    if not sample_path:
        print("ERROR: No voice sample found in voice_samples/.")
        print("Drop Hamza's recording (hamza.mp3, hamza.ogg, or hamza.wav) inside voice_samples/ and retry.")
        sys.exit(1)

    print(f"Uploading {sample_path.name} to ElevenLabs Instant Voice Cloning...")
    url = f"{ELEVENLABS_BASE_URL}/voices/add"
    headers = {"xi-api-key": api_key}
    data = {
        "name": "Hamza - Sada Demo",
        "description": "Sada Shark Tank live stage demo voice (consent verified).",
        "remove_background_noise": "true",
    }
    with sample_path.open("rb") as audio_file:
        files = [("files", (sample_path.name, audio_file, "application/octet-stream"))]
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(url, headers=headers, data=data, files=files)

    if resp.status_code != 200:
        print(f"ElevenLabs voice cloning failed (HTTP {resp.status_code}): {resp.text}")
        sys.exit(1)

    voice_id = resp.json().get("voice_id", "")
    print("\nSUCCESS! Voice cloned.")
    print(f"Add this line to your .env file:\nELEVENLABS_VOICE_ID={voice_id}\n")
    print("Then run: python scripts/generate_backup_audio.py")


async def generate_edge_tts_clip(text: str, out_path: Path, robotic: bool) -> bool:
    try:
        import edge_tts
    except ImportError:
        return False

    # Use Egyptian Arabic male voice; make "before_robotic" noticeably flat, slow, and mechanical
    voice = "ar-EG-ShakirNeural"
    if robotic:
        communicate = edge_tts.Communicate(
            text=text,
            voice=voice,
            rate="-28%",
            pitch="-18Hz",
            volume="-10%",
        )
    else:
        communicate = edge_tts.Communicate(
            text=text,
            voice=voice,
            rate="+0%",
            pitch="+2Hz",
        )
    await communicate.save(str(out_path))
    return out_path.exists() and out_path.stat().st_size > 1000


def generate_gtts_clip(text: str, out_path: Path, robotic: bool) -> bool:
    try:
        from gtts import gTTS
    except ImportError:
        return False
    # Always synthesize at normal crisp articulation; robotic DSP handles the scary mechanical effect
    tts = gTTS(text=text, lang="ar", slow=False)
    tts.save(str(out_path))
    return out_path.exists() and out_path.stat().st_size > 1000


def apply_scary_robot_dsp(mp3_path: Path) -> bool:
    """
    Transform a spoken Arabic MP3 into a harsh, eerie, metallic electrolarynx /
    scary robot voice using an STFT spectral-envelope vocoder, ring modulation,
    metallic comb resonance, and gritty speaker clipping.
    Preserves Arabic intelligibility while stripping all human warmth.
    """
    try:
        import lameenc
        import miniaudio
        import numpy as np
    except ImportError:
        return False

    sr = 24000
    decoded = miniaudio.decode_file(
        str(mp3_path),
        output_format=miniaudio.SampleFormat.SIGNED16,
        nchannels=1,
        sample_rate=sr,
    )
    pcm = np.frombuffer(decoded.samples, dtype=np.int16).astype(np.float32) / 32768.0
    if pcm.size < 1024:
        return False

    # Slightly deepen and slow by ~8% for an eerie heavy mechanical pace
    target_len = int(pcm.size * 1.08)
    x = np.interp(np.linspace(0, pcm.size - 1, target_len), np.arange(pcm.size), pcm).astype(np.float32)
    n = x.size
    t = np.arange(n, dtype=np.float32) / sr

    # 1. Build a cold, eerie mechanical carrier (buzzing sawtooth + dark sub-octave + metallic dissonance + crisp consonant hiss)
    saw_main = 2.0 * ((t * 76.0) % 1.0) - 1.0           # 76 Hz harsh electrolarynx buzz
    saw_sub = 2.0 * ((t * 50.5) % 1.0) - 1.0           # 50.5 Hz ominous sub-buzz
    metal_sine = np.sin(2.0 * np.pi * 154.5 * t)       # slight detuned metallic beat
    rng = np.random.default_rng(42)
    hiss = rng.standard_normal(n).astype(np.float32)
    carrier = (0.58 * saw_main + 0.28 * saw_sub + 0.18 * metal_sine + 0.09 * hiss).astype(np.float32)

    # 2. STFT Spectral-Envelope Channel Vocoder (replaces human pitch with monotone buzzing carrier)
    n_fft = 1024
    hop = 256
    win = np.hanning(n_fft).astype(np.float32)
    pad = n_fft
    x_pad = np.pad(x, (pad, pad))
    c_pad = np.pad(carrier, (pad, pad))
    out = np.zeros_like(x_pad)
    win_norm = np.zeros_like(x_pad)

    smooth_kernel = np.ones(11, dtype=np.float32) / 11.0
    for pos in range(0, x_pad.size - n_fft, hop):
        xf = x_pad[pos : pos + n_fft] * win
        cf = c_pad[pos : pos + n_fft] * win

        X = np.fft.rfft(xf)
        C = np.fft.rfft(cf)

        mag_x = np.abs(X)
        mag_c = np.abs(C) + 1e-6

        # Smooth spectral envelope extracts Arabic formants without human pitch
        env_x = np.convolve(mag_x, smooth_kernel, mode="same")
        env_c = np.convolve(mag_c, smooth_kernel, mode="same") + 1e-6

        Y = C * (env_x / env_c)
        yf = np.fft.irfft(Y, n=n_fft).astype(np.float32) * win
        out[pos : pos + n_fft] += yf
        win_norm[pos : pos + n_fft] += win * win

    vocoded = out[pad : pad + n] / np.maximum(win_norm[pad : pad + n], 1e-4)

    # 3. Blend ring-modulated speech so Arabic consonants stay super crisp & eerie
    ring_mod = x * (0.65 * np.sin(2.0 * np.pi * 88.0 * t) + 0.35 * np.sign(np.sin(2.0 * np.pi * 44.0 * t)))
    y = 0.72 * vocoded + 0.34 * ring_mod

    # 4. Metallic comb-filter tube resonance (vectorized for instant execution)
    def comb_filter(sig: np.ndarray, delay_ms: float, feedback: float, taps: int = 8) -> np.ndarray:
        d = max(1, int(sr * delay_ms / 1000.0))
        res = sig.copy()
        gain = feedback
        for k in range(1, taps + 1):
            shift = k * d
            if shift >= res.size:
                break
            res[shift:] += gain * sig[:-shift]
            gain *= feedback
        return res

    y = 0.65 * y + 0.35 * comb_filter(y, delay_ms=6.4, feedback=0.45)
    y = 0.75 * y + 0.25 * comb_filter(y, delay_ms=11.3, feedback=0.32)

    # 5. Gritty mechanical speaker distortion + nasal bandpass (160 Hz - 3400 Hz)
    y = np.tanh(y * 2.6)
    spec = np.fft.rfft(y)
    freqs = np.fft.rfftfreq(y.size, d=1.0 / sr)
    bp = ((freqs >= 160.0) & (freqs <= 3400.0)).astype(np.float32)
    # Emphasize harsh metallic mid-band (900 - 2400 Hz)
    mid_boost = 1.0 + 0.55 * np.exp(-0.5 * ((freqs - 1550.0) / 550.0) ** 2)
    y = np.fft.irfft(spec * bp * mid_boost, n=y.size).astype(np.float32)

    # 6. Noise-gate silence cleanly using original speech envelope
    abs_x = np.abs(x)
    gate_win = int(sr * 0.03)
    gate_env = np.convolve(abs_x, np.ones(gate_win, dtype=np.float32) / gate_win, mode="same")
    gate = np.clip((gate_env - 0.008) / 0.025, 0.0, 1.0)
    y = y * gate

    # Normalize cleanly to -1.5 dBFS
    peak = float(np.max(np.abs(y))) + 1e-6
    y = (y / peak) * 0.85
    pcm16 = np.clip(y * 32767.0, -32768, 32767).astype(np.int16)

    encoder = lameenc.Encoder()
    encoder.set_bit_rate(128)
    encoder.set_in_sample_rate(sr)
    encoder.set_channels(1)
    encoder.set_quality(2)
    mp3_bytes = encoder.encode(pcm16.tobytes()) + encoder.flush()
    mp3_path.write_bytes(mp3_bytes)
    return True


def generate_elevenlabs_clip(
    api_key: str,
    voice_id: str,
    model_id: str,
    text: str,
    out_path: Path,
) -> bool:
    models = [model_id]
    for fallback in ("eleven_flash_v2_5", "eleven_multilingual_v2"):
        if fallback not in models:
            models.append(fallback)

    with httpx.Client(timeout=45.0) as client:
        for candidate in models:
            url = f"{ELEVENLABS_BASE_URL}/text-to-speech/{voice_id}?output_format=mp3_44100_128"
            headers = {
                "xi-api-key": api_key,
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
            }
            payload = {
                "text": text,
                "model_id": candidate,
                "voice_settings": {"stability": 0.52, "similarity_boost": 0.80},
            }
            resp = client.post(url, headers=headers, json=payload)
            if resp.status_code == 200 and len(resp.content) > 1000:
                out_path.write_bytes(resp.content)
                return True
            print(f"  ElevenLabs ({candidate}) HTTP {resp.status_code}: {resp.text[:160]}")
    return False


def generate_offline_tone_fallback(out_path: Path, robotic: bool) -> None:
    """Last-resort offline playable audio fallback if no internet or TTS is available."""
    sample_rate = 22050
    duration_sec = 2.0
    n_samples = int(sample_rate * duration_sec)
    freq = 165.0 if robotic else 260.0
    temp_wav = out_path.with_suffix(".wav")
    with wave.open(str(temp_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_samples):
            t = i / sample_rate
            env = min(1.0, t * 8.0) * min(1.0, (duration_sec - t) * 8.0)
            val = int(14000 * env * math.sin(2.0 * math.pi * freq * t))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))
    # Keep bytes in target path so demo player still receives playable audio
    out_path.write_bytes(temp_wav.read_bytes())
    temp_wav.unlink(missing_ok=True)


async def build_all_clips(force_starter: bool = False) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    voice_id = os.getenv("ELEVENLABS_VOICE_ID", "").strip()
    tts_model = os.getenv("ELEVENLABS_TTS_MODEL", "eleven_flash_v2_5").strip() or "eleven_flash_v2_5"

    use_elevenlabs = bool(api_key and voice_id) and not force_starter
    if use_elevenlabs:
        print(f"Using ElevenLabs voice '{voice_id}' (model: {tts_model}) for restored clips.")
    else:
        print("Generating starter Arabic backup audio (Egyptian Arabic edge-tts / gTTS fallback).")

    edge_tts_available = True
    for clip in CLIPS:
        out_path = OUTPUT_DIR / clip["filename"]
        text = clip["text"]
        robotic = clip["robotic"]
        generated = False

        # Always keep before_robotic.mp3 robotic/flat; use ElevenLabs for Hamza's restored clips when configured
        if use_elevenlabs and not robotic:
            try:
                generated = generate_elevenlabs_clip(api_key, voice_id, tts_model, text, out_path)
                if generated:
                    print(f"  [ElevenLabs] {clip['filename']} ({out_path.stat().st_size:,} bytes)", flush=True)
            except Exception as exc:
                print(f"  ElevenLabs error for {clip['filename']}: {exc}", flush=True)

        if not generated and edge_tts_available:
            try:
                generated = await asyncio.wait_for(
                    generate_edge_tts_clip(text, out_path, robotic=robotic),
                    timeout=10.0,
                )
                if generated:
                    tag = "edge-tts robotic" if robotic else "edge-tts starter"
                    print(f"  [{tag}] {clip['filename']} ({out_path.stat().st_size:,} bytes)", flush=True)
            except Exception as exc:
                edge_tts_available = False
                print(f"  edge-tts unavailable ({type(exc).__name__}); falling back to gTTS for remaining clips.", flush=True)

        if not generated:
            try:
                generated = generate_gtts_clip(text, out_path, robotic=robotic)
                if generated:
                    print(f"  [gTTS starter] {clip['filename']} ({out_path.stat().st_size:,} bytes)", flush=True)
            except Exception as exc:
                print(f"  gTTS error for {clip['filename']}: {exc}", flush=True)

        if not generated:
            generate_offline_tone_fallback(out_path, robotic=robotic)
            print(f"  [offline fallback] {clip['filename']} ({out_path.stat().st_size:,} bytes)", flush=True)

        if robotic and out_path.exists():
            if apply_scary_robot_dsp(out_path):
                print(
                    f"  [scary robot vocoder DSP] {clip['filename']} ({out_path.stat().st_size:,} bytes)",
                    flush=True,
                )

    print(f"\nAll {len(CLIPS)} backup audio clips saved to: {OUTPUT_DIR}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Sada offline backup audio clips.")
    parser.add_argument(
        "--clone",
        action="store_true",
        help="Upload voice_samples/hamza.* to ElevenLabs Instant Voice Cloning and print voice_id.",
    )
    parser.add_argument(
        "--starter",
        action="store_true",
        help="Force starter TTS generation without calling ElevenLabs.",
    )
    args = parser.parse_args()

    if args.clone:
        api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
        if not api_key:
            print("ERROR: ELEVENLABS_API_KEY is missing in .env.")
            sys.exit(1)
        clone_hamza_voice(api_key)
        return

    asyncio.run(build_all_clips(force_starter=args.starter))


if __name__ == "__main__":
    main()
