DROP HAMZA'S VOICE RECORDING HERE

File name: hamza.mp3 (or hamza.ogg / hamza.wav)
Recommended length: 1 to 2 minutes of clean, natural Egyptian Arabic speech in a quiet room.
You can even forward 3 to 5 clean WhatsApp voice notes and merge or drop the best one here as hamza.mp3.

Next steps to clone Hamza's voice and regenerate backup audio:
1. Copy .env.example to .env and add your ELEVENLABS_API_KEY.
2. Run:
   .\.venv\Scripts\python.exe scripts\generate_backup_audio.py --clone
3. Copy the printed ELEVENLABS_VOICE_ID into your .env file.
4. Run again without --clone to generate all stage backup clips in Hamza's real voice:
   .\.venv\Scripts\python.exe scripts\generate_backup_audio.py
