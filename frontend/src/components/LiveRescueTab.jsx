import React, { useEffect, useRef, useState } from 'react';
import {
  Mic,
  Play,
  RotateCcw,
  ShieldCheck,
  Sparkles,
  Square,
  Volume2,
  Waves,
} from 'lucide-react';
import {
  enhanceRecordedBlob,
  hasArabicText,
  playAudioUrl,
  stopActiveAudio,
  waitMs,
} from '../utils/audio';

const SAMPLE_ARABIC_SENTENCE = 'يا ابني أنا بحبك وما تخافش عليا';

export default function LiveRescueTab({
  isDemoMode,
  activePlayback,
  onPlayBefore,
  onPlayAfter,
  onPlaybackChange,
}) {
  const [isRecording, setIsRecording] = useState(false);
  const [recordedBlob, setRecordedBlob] = useState(null);
  const [recordedRawUrl, setRecordedRawUrl] = useState(null);
  const [recordedSeconds, setRecordedSeconds] = useState(0);
  const [capturedTranscript, setCapturedTranscript] = useState('');
  const [speechLang, setSpeechLang] = useState('ar-EG');
  const [isRestoring, setIsRestoring] = useState(false);
  const [restoredAudioUrl, setRestoredAudioUrl] = useState(null);
  const [restoredCaption, setRestoredCaption] = useState(SAMPLE_ARABIC_SENTENCE);
  const [statusNote, setStatusNote] = useState(
    'Record your own whisper/speech into the mic, or test the robotic sample below.'
  );

  const canvasRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const recognitionRef = useRef(null);
  const transcriptAccumRef = useRef('');
  const chunksRef = useRef([]);
  const audioCtxRef = useRef(null);
  const analyserRef = useRef(null);
  const streamRef = useRef(null);
  const animFrameRef = useRef(null);
  const timerRef = useRef(null);

  // Animate waveform canvas continuously based on mic level or processing/playback state
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let phase = 0;

    const draw = () => {
      const { width, height } = canvas;
      ctx.clearRect(0, 0, width, height);

      ctx.strokeStyle = 'rgba(148, 163, 184, 0.14)';
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, height / 2);
      ctx.lineTo(width, height / 2);
      ctx.stroke();

      const bars = 48;
      const gap = width / bars;

      let freqData = null;
      if (isRecording && analyserRef.current) {
        freqData = new Uint8Array(analyserRef.current.frequencyBinCount);
        analyserRef.current.getByteFrequencyData(freqData);
      }

      for (let i = 0; i < bars; i++) {
        let amp = 0.08;
        if (freqData) {
          const bin = Math.floor((i / bars) * (freqData.length * 0.65));
          amp = Math.max(0.1, freqData[bin] / 255);
        } else if (isRestoring) {
          amp = 0.28 + 0.62 * Math.abs(Math.sin(phase * 2.1 + i * 0.32));
        } else if (activePlayback === 'before') {
          amp = 0.25 + 0.18 * ((i + Math.floor(phase * 6)) % 3 === 0 ? 1 : 0.4);
        } else if (activePlayback === 'after') {
          amp =
            0.22 +
            0.68 *
              Math.abs(Math.sin(phase * 1.45 + i * 0.26)) *
              (0.55 + 0.45 * Math.cos(i * 0.18 - phase));
        } else {
          amp = 0.09 + 0.05 * Math.sin(phase * 0.6 + i * 0.35);
        }

        const barHeight = Math.max(6, amp * (height - 20));
        const x = i * gap + gap * 0.2;
        const y = (height - barHeight) / 2;
        const barWidth = Math.max(3, gap * 0.56);

        if (activePlayback === 'before') {
          ctx.fillStyle = '#94A3B8';
        } else if (isRecording) {
          ctx.fillStyle = '#22D3EE';
        } else if (isRestoring || activePlayback === 'after') {
          const grad = ctx.createLinearGradient(0, y, 0, y + barHeight);
          grad.addColorStop(0, '#22D3EE');
          grad.addColorStop(1, '#0EA5A4');
          ctx.fillStyle = grad;
        } else {
          ctx.fillStyle = 'rgba(14, 165, 164, 0.45)';
        }

        ctx.beginPath();
        ctx.roundRect(x, y, barWidth, barHeight, 4);
        ctx.fill();
      }

      phase += 0.08;
      animFrameRef.current = requestAnimationFrame(draw);
    };

    animFrameRef.current = requestAnimationFrame(draw);
    return () => {
      if (animFrameRef.current) cancelAnimationFrame(animFrameRef.current);
    };
  }, [isRecording, isRestoring, activePlayback]);

  // Clean up streams on unmount
  useEffect(() => {
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
      if (recognitionRef.current) {
        try {
          recognitionRef.current.stop();
        } catch {
          // ignore
        }
      }
      if (streamRef.current) streamRef.current.getTracks().forEach((t) => t.stop());
      if (audioCtxRef.current) audioCtxRef.current.close().catch(() => {});
    };
  }, []);

  const clearRecording = () => {
    if (recordedRawUrl) URL.revokeObjectURL(recordedRawUrl);
    if (restoredAudioUrl?.startsWith('blob:')) URL.revokeObjectURL(restoredAudioUrl);
    setRecordedBlob(null);
    setRecordedRawUrl(null);
    setRestoredAudioUrl(null);
    setCapturedTranscript('');
    setRestoredCaption(SAMPLE_ARABIC_SENTENCE);
    setRecordedSeconds(0);
    setStatusNote('Reset to stage sample mode. Click Record Whisper to capture your own voice.');
  };

  const startRecording = async () => {
    stopActiveAudio();
    onPlaybackChange(null);

    if (!navigator.mediaDevices?.getUserMedia) {
      setStatusNote('Microphone API is unavailable in this browser. Using backup demo audio.');
      return;
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      streamRef.current = stream;

      const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      audioCtxRef.current = audioCtx;
      const source = audioCtx.createMediaStreamSource(stream);
      const analyser = audioCtx.createAnalyser();
      analyser.fftSize = 256;
      source.connect(analyser);
      analyserRef.current = analyser;

      const recorder = new MediaRecorder(stream);
      chunksRef.current = [];
      recorder.ondataavailable = (e) => {
        if (e.data && e.data.size > 0) chunksRef.current.push(e.data);
      };
      recorder.onstop = () => {
        const blob = new Blob(chunksRef.current, { type: recorder.mimeType || 'audio/webm' });
        if (recordedRawUrl) URL.revokeObjectURL(recordedRawUrl);
        setRecordedBlob(blob);
        setRecordedRawUrl(URL.createObjectURL(blob));
        setStatusNote(
          'Recording captured! Click "Restore My Real Voice" to hear your words restored cleanly.'
        );
      };

      // Also start live Web Speech Recognition to capture exact spoken words for clear synthesis
      transcriptAccumRef.current = '';
      setCapturedTranscript('');
      const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (SpeechRec) {
        try {
          const rec = new SpeechRec();
          rec.lang = speechLang;
          rec.continuous = true;
          rec.interimResults = true;
          rec.onresult = (event) => {
            let full = '';
            for (let i = 0; i < event.results.length; i++) {
              full += event.results[i][0].transcript + ' ';
            }
            const clean = full.trim();
            transcriptAccumRef.current = clean;
            setCapturedTranscript(clean);
          };
          rec.onerror = () => {
            // Silently ignore recognition errors; raw audio enhancer still works
          };
          rec.start();
          recognitionRef.current = rec;
        } catch {
          recognitionRef.current = null;
        }
      }

      mediaRecorderRef.current = recorder;
      recorder.start();
      setIsRecording(true);
      setRecordedSeconds(0);
      setStatusNote('Listening... Speak or whisper into the microphone, then click Stop.');

      timerRef.current = setInterval(() => {
        setRecordedSeconds((s) => s + 1);
      }, 1000);
    } catch {
      setStatusNote('Microphone permission declined. Please allow mic access in the browser bar.');
    }
  };

  const stopRecording = () => {
    if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop();
      } catch {
        // ignore
      }
      recognitionRef.current = null;
    }
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop();
    }
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
    }
    if (audioCtxRef.current) {
      audioCtxRef.current.close().catch(() => {});
      audioCtxRef.current = null;
      analyserRef.current = null;
    }
    setIsRecording(false);
  };

  const handleRestoreVoice = async () => {
    if (isRecording) {
      stopRecording();
      await waitMs(220);
    }
    stopActiveAudio();
    onPlaybackChange(null);
    setIsRestoring(true);
    setStatusNote('Cleaning whisper audio and restoring your exact words...');

    const spokenText = capturedTranscript.trim();

    // If offline DEMO MODE is forced AND user did not record a custom clip, play stage backup
    if (isDemoMode && !recordedBlob && !spokenText) {
      await waitMs(1200);
      setIsRestoring(false);
      setRestoredCaption(SAMPLE_ARABIC_SENTENCE);
      setStatusNote('Restored voice ready (Watermarked). Playing Hamza - Demo Profile...');
      onPlayAfter('/backup-audio/after_restored.mp3');
      return;
    }

    // If user recorded custom speech or entered/captured words, ALWAYS restore THEIR exact words!
    if (recordedBlob || spokenText) {
      if (!isDemoMode) {
        try {
          const formData = new FormData();
          if (recordedBlob) {
            formData.append('audio', recordedBlob, 'whisper.webm');
          } else {
            formData.append('audio', new Blob(['dummy'], { type: 'audio/webm' }), 'whisper.webm');
          }
          if (spokenText) {
            formData.append('transcript', spokenText);
          }

          const resp = await fetch('/api/speech-to-speech', {
            method: 'POST',
            body: formData,
          });

          if (resp.ok) {
            const outBlob = await resp.blob();
            const modeHeader = resp.headers.get('X-Sada-Mode') || 'live';
            if (restoredAudioUrl?.startsWith('blob:')) URL.revokeObjectURL(restoredAudioUrl);
            const objectUrl = URL.createObjectURL(outBlob);
            setRestoredAudioUrl(objectUrl);
            if (spokenText) setRestoredCaption(spokenText);
            setIsRestoring(false);
            setStatusNote(
              modeHeader === 'elevenlabs'
                ? 'Live cloned voice restored (ElevenLabs • Watermarked). Playing now...'
                : 'Your exact words restored clearly (Watermarked). Playing now...'
            );
            onPlayAfter(objectUrl);
            return;
          }
        } catch {
          // Fall through cleanly to client-side Web Audio Whisper Enhancer
        }
      }

      // Client-side real Web Audio Whisper Enhancer (amplifies & cleans THEIR exact recorded voice!)
      if (recordedBlob) {
        try {
          const enhancedUrl = await enhanceRecordedBlob(recordedBlob);
          if (restoredAudioUrl?.startsWith('blob:')) URL.revokeObjectURL(restoredAudioUrl);
          setRestoredAudioUrl(enhancedUrl);
          setRestoredCaption(spokenText || 'Your recorded voice (enhanced & amplified)');
          setIsRestoring(false);
          setStatusNote(
            'Your exact recording has been cleaned & boosted locally (Watermarked). Playing now...'
          );
          onPlayAfter(enhancedUrl);
          return;
        } catch {
          if (recordedRawUrl) {
            setIsRestoring(false);
            setStatusNote('Playing your captured recording...');
            onPlayAfter(recordedRawUrl);
            return;
          }
        }
      }
    }

    // No custom recording yet -> restore the built-in stage sample
    await waitMs(1100);
    setIsRestoring(false);
    setRestoredCaption(SAMPLE_ARABIC_SENTENCE);
    setStatusNote('Restored voice ready (Watermarked). Playing Hamza - Demo Profile...');
    onPlayAfter('/backup-audio/after_restored.mp3');
  };

  const captionIsArabic = hasArabicText(restoredCaption);

  return (
    <div className="space-y-6">
      {/* Main Waveform & Capture Studio Card */}
      <div className="rounded-2xl bg-[#0F2A44] border border-slate-700/70 p-6 md:p-7 shadow-xl">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-5">
          <div>
            <h2 className="text-2xl font-bold text-white flex items-center gap-2.5">
              <Waves className="w-6 h-6 text-[#22D3EE]" />
              Live Whisper Rescue
            </h2>
            <p className="text-sm text-slate-300 mt-1">
              Record your own whisper or voice, then click Restore to hear your exact words clearly.
            </p>
          </div>

          <div className="flex items-center gap-2">
            {/* Mic language toggle for live Arabic/English speech capture */}
            <div className="inline-flex rounded-full bg-[#0B1B2B] border border-slate-700 p-0.5 text-xs">
              <button
                type="button"
                onClick={() => setSpeechLang('ar-EG')}
                className={`px-2.5 py-1 rounded-full font-semibold transition ${
                  speechLang === 'ar-EG' ? 'bg-[#0EA5A4] text-[#071522]' : 'text-slate-300'
                }`}
              >
                AR
              </button>
              <button
                type="button"
                onClick={() => setSpeechLang('en-US')}
                className={`px-2.5 py-1 rounded-full font-semibold transition ${
                  speechLang === 'en-US' ? 'bg-[#0EA5A4] text-[#071522]' : 'text-slate-300'
                }`}
              >
                EN
              </button>
            </div>

            <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-[#0B1B2B] border border-[#0EA5A4]/40 text-xs text-slate-200">
              <span
                className={`w-2.5 h-2.5 rounded-full ${
                  isRecording
                    ? 'bg-rose-500 animate-pulse'
                    : isRestoring
                      ? 'bg-[#22D3EE] animate-pulse'
                      : 'bg-[#0EA5A4]'
                }`}
              />
              {isRecording
                ? `Recording (0:${String(recordedSeconds).padStart(2, '0')})`
                : isRestoring
                  ? 'Restoring Voice...'
                  : activePlayback === 'after'
                    ? 'Playing Restored Voice'
                    : activePlayback === 'before'
                      ? 'Playing Robotic Sample'
                      : 'Ready on Stage'}
            </div>
          </div>
        </div>

        {/* Live Waveform Canvas */}
        <div className="rounded-xl bg-[#0B1B2B] border border-slate-700/70 p-4 mb-5">
          <canvas
            ref={canvasRef}
            width={920}
            height={130}
            className="w-full h-[120px] block rounded-lg"
          />
          <p className="text-center text-xs text-slate-400 mt-2">{statusNote}</p>
        </div>

        {/* Captured Live Speech / Recording Bar */}
        {(isRecording || recordedBlob || capturedTranscript) && (
          <div className="mb-5 p-3.5 rounded-xl bg-[#0B1B2B]/90 border border-[#0EA5A4]/40 flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
            <div className="flex-1 min-w-0">
              <div className="text-[11px] font-semibold text-[#22D3EE] mb-1">
                Captured Speech (editable before restoring):
              </div>
              <input
                type="text"
                value={capturedTranscript}
                onChange={(e) => setCapturedTranscript(e.target.value)}
                dir={hasArabicText(capturedTranscript) || speechLang === 'ar-EG' ? 'rtl' : 'ltr'}
                placeholder={
                  isRecording
                    ? 'Listening to your words...'
                    : 'Your mic audio is ready (or type words here if whisper was very quiet)'
                }
                className="w-full rounded-lg bg-[#11263B] border border-slate-700 focus:border-[#22D3EE] px-3 py-1.5 text-sm font-arabic text-white outline-none"
              />
            </div>

            <div className="flex items-center gap-2 shrink-0">
              {recordedRawUrl && (
                <button
                  type="button"
                  onClick={() => playAudioUrl(recordedRawUrl)}
                  className="px-3 py-2 rounded-lg bg-[#11263B] hover:bg-[#173552] border border-slate-600 text-xs font-semibold text-slate-200 flex items-center gap-1.5 transition"
                >
                  <Play className="w-3.5 h-3.5 fill-current" />
                  Raw Mic
                </button>
              )}
              <button
                type="button"
                onClick={clearRecording}
                title="Reset back to stage sample"
                className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-300 flex items-center gap-1.5 transition"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                Reset
              </button>
            </div>
          </div>
        )}

        {/* Primary Stage Controls */}
        <div className="flex flex-wrap items-center justify-center gap-4">
          {!isRecording ? (
            <button
              type="button"
              onClick={startRecording}
              disabled={isRestoring}
              className="px-6 py-4 rounded-xl bg-[#11263B] hover:bg-[#173552] border-2 border-[#22D3EE]/70 text-white font-bold text-base transition flex items-center gap-3 shadow-lg"
            >
              <span className="w-9 h-9 rounded-full bg-[#22D3EE]/20 flex items-center justify-center">
                <Mic className="w-5 h-5 text-[#22D3EE]" />
              </span>
              Record Whisper (Mic)
            </button>
          ) : (
            <button
              type="button"
              onClick={stopRecording}
              className="px-6 py-4 rounded-xl bg-rose-600 hover:bg-rose-500 text-white font-bold text-base transition flex items-center gap-3 shadow-lg shadow-rose-900/40"
            >
              <Square className="w-5 h-5 fill-current" />
              Stop Recording
            </button>
          )}

          <button
            type="button"
            onClick={onPlayBefore}
            disabled={isRestoring}
            className="px-5 py-4 rounded-xl bg-[#0B1B2B] hover:bg-slate-800 border border-slate-600 text-slate-100 font-semibold text-base transition flex items-center gap-2.5"
          >
            <Volume2 className="w-5 h-5 text-slate-300" />
            Play Sample Robotic Voice
          </button>

          <button
            type="button"
            onClick={handleRestoreVoice}
            disabled={isRestoring}
            className="px-7 py-4 rounded-xl bg-[#0EA5A4] hover:bg-[#14b8b7] disabled:opacity-60 text-[#071522] font-extrabold text-base transition flex items-center gap-2.5 shadow-lg shadow-[#0EA5A4]/30"
          >
            <Sparkles className="w-5 h-5" />
            {isRestoring ? 'Restoring Voice...' : 'Restore My Real Voice'}
          </button>
        </div>
      </div>

      {/* Side-by-side Before vs After Comparison Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* BEFORE CARD */}
        <div
          className={`rounded-2xl p-6 border transition shadow-lg ${
            activePlayback === 'before'
              ? 'bg-[#11263B] border-slate-400 ring-1 ring-slate-400/40'
              : 'bg-[#0F2A44]/85 border-slate-700/70'
          }`}
        >
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-bold uppercase tracking-wider px-2.5 py-1 rounded-full bg-slate-700/80 text-slate-200">
              Before (Robotic / Whisper)
            </span>
            <span className="text-xs text-slate-400">Key: 1</span>
          </div>

          <p
            dir="rtl"
            className="font-arabic text-2xl font-bold text-slate-200 leading-relaxed my-4 text-right"
          >
            &ldquo;{SAMPLE_ARABIC_SENTENCE}&rdquo;
          </p>
          <p className="text-xs text-slate-400 mb-5">
            Harsh mechanical buzz that hides emotion and feels unnatural in Egyptian Arabic.
          </p>

          <button
            type="button"
            onClick={onPlayBefore}
            className="w-full py-3.5 rounded-xl bg-[#0B1B2B] hover:bg-slate-800 border border-slate-600 text-white font-semibold text-sm flex items-center justify-center gap-2 transition"
          >
            <Play className="w-4 h-4 fill-current" />
            {activePlayback === 'before' ? 'Playing Robotic Voice...' : 'Play Before Sample'}
          </button>
        </div>

        {/* AFTER CARD */}
        <div
          className={`rounded-2xl p-6 border transition shadow-lg ${
            activePlayback === 'after'
              ? 'bg-[#11263B] border-[#22D3EE] ring-2 ring-[#22D3EE]/35'
              : 'bg-[#0F2A44] border-[#0EA5A4]/55'
          }`}
        >
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-bold uppercase tracking-wider px-2.5 py-1 rounded-full bg-[#0EA5A4]/20 text-[#22D3EE]">
              After (Real Sada Voice)
            </span>
            <span className="text-xs text-[#22D3EE] flex items-center gap-1">
              <ShieldCheck className="w-3.5 h-3.5" />
              Watermarked • Key: 2
            </span>
          </div>

          <p
            dir={captionIsArabic ? 'rtl' : 'ltr'}
            className={`text-2xl font-bold text-white leading-relaxed my-4 ${
              captionIsArabic ? 'font-arabic text-right' : 'text-left'
            }`}
          >
            &ldquo;{restoredCaption}&rdquo;
          </p>
          <p className="text-xs text-[#EEF8F8]/80 mb-5">
            Warm, clear voice restored from 3 to 5 old WhatsApp voice notes.
          </p>

          <button
            type="button"
            onClick={() => onPlayAfter(restoredAudioUrl || '/backup-audio/after_restored.mp3')}
            className="w-full py-3.5 rounded-xl bg-[#0EA5A4] hover:bg-[#13b7b6] text-[#071522] font-extrabold text-sm flex items-center justify-center gap-2 transition shadow-md shadow-[#0EA5A4]/25"
          >
            <Play className="w-4 h-4 fill-current" />
            {activePlayback === 'after'
              ? 'Playing Real Sada Voice...'
              : 'Play After (Restored Voice)'}
          </button>
        </div>
      </div>
    </div>
  );
}
