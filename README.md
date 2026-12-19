<p align="center">
  <img src="assets/sada_logo.png" width="110" alt="Sada Logo" />
</p>

<h1 align="center">Sada (صدى) | Your Voice, Never Lost</h1>

<p align="center">
  <strong>صوتك راجعلك • Human • Instant • Arabic-First</strong><br/>
  Software-only Egyptian Arabic voice restoration web app &amp; Shark Tank pitch built at Nile University (ENGL 202).
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Backend-FastAPI-0EA5A4?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Frontend-React%20%2B%20Vite-0F2A44?style=flat-square&logo=react&logoColor=22D3EE" alt="React + Vite" />
  <img src="https://img.shields.io/badge/Styling-Tailwind%20CSS-0F2A44?style=flat-square&logo=tailwindcss&logoColor=22D3EE" alt="Tailwind CSS" />
  <img src="https://img.shields.io/badge/Audio-Web%20Audio%20%2B%20ElevenLabs-0EA5A4?style=flat-square" alt="Audio Pipeline" />
  <img src="https://img.shields.io/badge/100%25%20Software-Zero%20Hardware-22D3EE?style=flat-square&labelColor=0F2A44" alt="Software Only" />
</p>

---

## Overview

**Sada (صدى)** helps stroke survivors, laryngeal cancer patients, and others who lose their voice get their real Egyptian Arabic voice back using **3 to 5 old WhatsApp voice notes** on any everyday smartphone. Zero neck devices, zero extra hardware.

<p align="center">
  <img src="assets/solution_visual.png" width="760" alt="Legacy Neck Devices vs Sada Software App" />
</p>

### Core Product Modes
1. **Voice Vault (WhatsApp Rescue):** Save a 60-second recording early before surgery, or upload 3 to 5 old WhatsApp voice notes (`.ogg`, `.opus`, `.mp3`, `.wav`, `.m4a`). Includes a live consent safety gate and encrypted vault pipeline.
2. **Live Whisper Rescue:** Records faint whispers via Web Audio API with a live waveform canvas and restores natural Egyptian Arabic speech (ElevenLabs Speech-to-Speech when configured, plus built-in local speech capture and vocal enhancer out of the box).
3. **Instant Speak & Quick Board:** Live Arabic/English typing box, 4 large one-tap everyday Egyptian Arabic buttons, and contextual **AI Smart Replies** so tired patients can answer in one tap.
4. **Built-in Trust & Stage Failsafe:** Consent verification gate, invisible digital audio watermarking (`X-Watermarked: true`), and a discreet **`Ctrl+Shift+D`** offline backup switch for live stage demos.

---

## Architecture & Repository Layout

```text
sada-shark-tank/
├── backend/                  # FastAPI server (ElevenLabs STS/TTS proxy, local TTS fallback, uploads, Smart Replies)
├── frontend/                 # Vite + React + Tailwind projector-ready dark UI + offline backup MP3 clips
├── scripts/                  # Asset charts, robotic vocoder DSP, voice cloning, PPTX deck & DOCX cue card builders
├── assets/                   # High-DPI brand logo, Use-of-Funds donut, Revenue outlook & comparison visuals
├── deliverables/             # 12-slide PowerPoint deck, pitch script, Top-10 Q&A shield, printable cue cards
├── voice_samples/            # Drop folder for voice cloning sample (hamza.mp3 / .ogg / .wav)
├── setup.ps1                 # One-click Windows environment setup & generator runner
└── start.ps1                 # One-click launcher (FastAPI :8000 + Vite :5173 + auto browser open)
```

---

## Quick Start (Windows PowerShell)

### First-Time Setup (Fresh Machine)
```powershell
.\setup.ps1
```

### Launch the Live Demo in One Command
```powershell
.\start.ps1
```
Opens the Sada demo at `http://localhost:5173` connected to FastAPI at `http://127.0.0.1:8000`.

### Optional: Connect Hamza's Real Cloned Voice (ElevenLabs API)
Out of the box, Sada runs live using the built-in local Arabic/English engine and pre-generated stage clips. To switch to **Hamza's real cloned voice**:

1. Place a clean 1 to 2 minute Egyptian Arabic recording inside `voice_samples/` named **`hamza.mp3`** (or `.ogg` / `.wav`).
2. Copy `.env.example` to `.env` in the project root and add your `ELEVENLABS_API_KEY`.
3. Clone the voice and retrieve `ELEVENLABS_VOICE_ID`:
   ```powershell
   .\.venv\Scripts\python.exe scripts\generate_backup_audio.py --clone
   ```
4. Paste `ELEVENLABS_VOICE_ID=...` into `.env`, then regenerate the stage backup clips:
   ```powershell
   .\.venv\Scripts\python.exe scripts\generate_backup_audio.py
   ```
5. Restart `.\start.ps1`. The app automatically detects your credentials and runs on **LIVE API (ElevenLabs)**.

---

## Stage Day Checklist (English & Arabic)

### English
- **Hotkeys:** `Ctrl+Shift+D` toggles `LIVE API` vs. `DEMO MODE (Offline Backup)` | `1` plays Before (Robotic) | `2` plays After (Restored) | `3` plays Judge Greeting.
- **Window Setup:** Keep `deliverables/Sada_Shark_Tank_Deck.pptx` in Fullscreen Slide Show with `http://localhost:5173` directly behind it for a clean `Alt+Tab` on Slide 5.
- **Stage Roles:** Hamza acts as the patient (whispers into the laptop mic, then stays silent while his voice plays). Lotfe drives the laptop and invites a Shark to give any live Arabic or English sentence.
- **USB Backup:** Copy `deliverables/` and `frontend/public/backup-audio/` to a USB drive before class.

### قائمة يوم العرض (بالعربي)
- **اختبار الصوت:** وصل اللابتوب بسماعات القاعة وجرّب أزرار **`1`** (الصوت الآلي المخيف)، **`2`** (الصوت الحقيقي)، و **`3`** (ترحيب لجنة التحكيم).
- **اختبار وضع الطوارئ (`Ctrl+Shift+D`):** اضغط `Ctrl+Shift+D` قبل العرض للتأكد من التحويل الفوري لوضع `DEMO MODE` بدون إنترنت لو الواي فاي فصل.
- **تجهيز النوافذ:** افتح ملف الباوربوينت `Sada_Shark_Tank_Deck.pptx` بوضع العرض الكامل وخلّي موقع `http://localhost:5173` جاهز وراه بضغطة `Alt+Tab` عند الشريحة رقم 5.
- **أدوار المسرح:** حمزة بيمثل دور المريض (يهمس بهدوء في مايك اللابتوب ثم يصمت تماماً وقت تشغيل صوته الحقيقي). لطفي بيشغل اللابتوب ويطلب من أحد الحكام جملة مباشرة بالعربي أو الإنجليزي.
- **نسخة احتياطية على فلاشة:** انسخ مجلد `deliverables/` ومجلد `frontend/public/backup-audio/` على فلاشة USB قبل العرض.

---

## Team

- **Hamza Ahmed Ismael (Co-Founder & CEO):** Final-year CS student at Nile University (full-stack web engineering + 3 years business operations in 6th of October City).
- **Lotfe Eissah (Co-Founder & CTO):** Final-year CS student at Nile University (audio processing, backend architecture, consent workflows, and cloud hosting).
