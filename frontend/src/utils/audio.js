/**
 * Shared audio playback, local Whisper enhancement, offline speech fallback,
 * and Smart Reply utilities.
 */

let activeAudio = null;

export function stopActiveAudio() {
  if (activeAudio) {
    try {
      activeAudio.pause();
      activeAudio.currentTime = 0;
    } catch {
      // Ignore cleanup errors
    }
    activeAudio = null;
  }
  if (typeof window !== 'undefined' && window.speechSynthesis) {
    try {
      window.speechSynthesis.cancel();
    } catch {
      // Ignore speechSynthesis cancel errors
    }
  }
}

export function playAudioUrl(url, { onStart, onEnd, onError } = {}) {
  stopActiveAudio();
  const resolvedUrl =
    url.startsWith('/backup-audio/') && !url.includes('?') ? `${url}?v=2` : url;
  const audio = new Audio(resolvedUrl);
  activeAudio = audio;

  audio.onplay = () => {
    if (onStart) onStart();
  };
  audio.onended = () => {
    if (activeAudio === audio) activeAudio = null;
    if (onEnd) onEnd();
  };
  audio.onerror = (err) => {
    if (activeAudio === audio) activeAudio = null;
    if (onError) onError(err);
  };

  audio.play().catch((err) => {
    if (onError) onError(err);
  });

  return audio;
}

export function speakWithBrowserFallback(text, { onStart, onEnd, onError } = {}) {
  stopActiveAudio();
  if (typeof window === 'undefined' || !window.speechSynthesis) {
    if (onError) onError(new Error('Browser speech synthesis unavailable'));
    return false;
  }

  const utterance = new SpeechSynthesisUtterance(text);
  const arabic = hasArabicText(text);
  utterance.lang = arabic ? 'ar-EG' : 'en-US';
  utterance.rate = 0.96;

  const voices = window.speechSynthesis.getVoices();
  if (voices.length) {
    const preferred = voices.find((v) =>
      arabic ? v.lang.toLowerCase().startsWith('ar') : v.lang.toLowerCase().startsWith('en')
    );
    if (preferred) utterance.voice = preferred;
  }

  utterance.onstart = () => {
    if (onStart) onStart();
  };
  utterance.onend = () => {
    if (onEnd) onEnd();
  };
  utterance.onerror = (err) => {
    if (onError) onError(err);
  };

  window.speechSynthesis.speak(utterance);
  return true;
}

/**
 * Enhances a browser-recorded whisper/voice Blob using Web Audio API
 * (high-pass rumble removal + vocal warmth & clarity EQ + dynamic compression + normalization)
 * and returns a playable WAV Object URL containing the user's exact spoken words.
 */
export async function enhanceRecordedBlob(blob) {
  const arrayBuffer = await blob.arrayBuffer();
  const AudioCtx = window.AudioContext || window.webkitAudioContext;
  const decodeCtx = new AudioCtx();
  let decoded;
  try {
    decoded = await decodeCtx.decodeAudioData(arrayBuffer.slice(0));
  } finally {
    decodeCtx.close().catch(() => {});
  }

  const sr = decoded.sampleRate;
  const offline = new OfflineAudioContext(1, decoded.length, sr);
  const source = offline.createBufferSource();
  source.buffer = decoded;

  // High-pass filter removes desk thumps & low room hum
  const hp = offline.createBiquadFilter();
  hp.type = 'highpass';
  hp.frequency.value = 90;

  // Warm chest voice boost
  const warmth = offline.createBiquadFilter();
  warmth.type = 'peaking';
  warmth.frequency.value = 230;
  warmth.Q.value = 1.0;
  warmth.gain.value = 5.5;

  // Consonant & speech clarity boost
  const presence = offline.createBiquadFilter();
  presence.type = 'peaking';
  presence.frequency.value = 2600;
  presence.Q.value = 1.1;
  presence.gain.value = 6.5;

  // Compressor lifts faint whispers up clearly
  const comp = offline.createDynamicsCompressor();
  comp.threshold.value = -34;
  comp.knee.value = 18;
  comp.ratio.value = 6;
  comp.attack.value = 0.006;
  comp.release.value = 0.14;

  source.connect(hp);
  hp.connect(warmth);
  warmth.connect(presence);
  presence.connect(comp);
  comp.connect(offline.destination);
  source.start(0);

  const rendered = await offline.startRendering();
  const samples = rendered.getChannelData(0);

  // Peak normalize cleanly to 0.90
  let peak = 0.0001;
  for (let i = 0; i < samples.length; i++) {
    const a = Math.abs(samples[i]);
    if (a > peak) peak = a;
  }
  const gain = Math.min(10.0, 0.9 / peak);
  const wavBlob = encodeMonoWav(samples, sr, gain);
  return URL.createObjectURL(wavBlob);
}

function encodeMonoWav(floatSamples, sampleRate, gain = 1.0) {
  const buffer = new ArrayBuffer(44 + floatSamples.length * 2);
  const view = new DataView(buffer);

  const writeStr = (offset, str) => {
    for (let i = 0; i < str.length; i++) {
      view.setUint8(offset + i, str.charCodeAt(i));
    }
  };

  writeStr(0, 'RIFF');
  view.setUint32(4, 36 + floatSamples.length * 2, true);
  writeStr(8, 'WAVE');
  writeStr(12, 'fmt ');
  view.setUint32(16, 16, true); // PCM chunk size
  view.setUint16(20, 1, true); // PCM format
  view.setUint16(22, 1, true); // mono
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  writeStr(36, 'data');
  view.setUint32(40, floatSamples.length * 2, true);

  let offset = 44;
  for (let i = 0; i < floatSamples.length; i++) {
    const s = Math.max(-1, Math.min(1, floatSamples[i] * gain));
    view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7fff, true);
    offset += 2;
  }
  return new Blob([buffer], { type: 'audio/wav' });
}

export function waitMs(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export function hasArabicText(text) {
  return /[\u0600-\u06FF]/.test(text || '');
}

export const QUICK_PHRASES = [
  {
    id: 'water',
    arabic: 'عايز مية',
    english: 'I need water',
    backupUrl: '/backup-audio/phrase_water.mp3',
  },
  {
    id: 'doctor',
    arabic: 'نادي الدكتور',
    english: 'Call the doctor',
    backupUrl: '/backup-audio/phrase_doctor.mp3',
  },
  {
    id: 'ok',
    arabic: 'أنا كويس، ما تخافوش',
    english: "I'm okay, don't worry",
    backupUrl: '/backup-audio/phrase_ok.mp3',
  },
  {
    id: 'thanks',
    arabic: 'شكراً لحضراتكم',
    english: 'Thank you all',
    backupUrl: '/backup-audio/phrase_thanks.mp3',
  },
];

/**
 * Returns a pre-cached local MP3 ONLY when the text strictly matches that clip.
 * Never returns an unrelated phrase for arbitrary user sentences or Smart Replies.
 */
export function matchExactBackupUrl(text) {
  const normalized = (text || '').trim();
  const hit = QUICK_PHRASES.find((p) => p.arabic === normalized);
  if (hit) return hit.backupUrl;
  if (normalized === 'يا ابني أنا بحبك وما تخافش عليا') {
    return '/backup-audio/after_restored.mp3';
  }
  if (normalized === 'أهلاً بيكم في شارك تانك، أنا صوت حمزة الحقيقي مع صدى') {
    return '/backup-audio/judge_demo.mp3';
  }
  return null;
}

export function generateOfflineSmartReplies(prompt) {
  const cleaned = (prompt || '').trim();
  const lower = cleaned.toLowerCase();
  const arabic = hasArabicText(cleaned);

  if (arabic) {
    if (/شاي|قهوة|تشرب|عصير|نسكافيه/.test(cleaned)) {
      return {
        detected_language: 'ar',
        replies: [
          { text: 'شاي خفيف من فضلك', label: 'Tea', language: 'ar' },
          { text: 'قهوة سادة لو سمحت', label: 'Coffee', language: 'ar' },
          { text: 'كوباية مية بس، شكراً', label: 'Just water', language: 'ar' },
        ],
      };
    }
    if (/تاكل|أكل|جعان|فطار|غدا|عشا|شوربة/.test(cleaned)) {
      return {
        detected_language: 'ar',
        replies: [
          { text: 'أيوه، عايز حاجة خفيفة', label: 'Light meal', language: 'ar' },
          { text: 'شوربة دافية لو سمحت', label: 'Warm soup', language: 'ar' },
          { text: 'مش جعان دلوقتي، شكراً', label: 'Not now', language: 'ar' },
        ],
      };
    }
    if (/وجع|تعبان|عامل إيه|اخبارك|أخبارك|حاسس|كويس/.test(cleaned)) {
      return {
        detected_language: 'ar',
        replies: [
          { text: 'الحمد لله، أنا كويس دلوقتي', label: 'Feeling okay', language: 'ar' },
          { text: 'تعبان شوية وعايز أرتاح', label: 'Need rest', language: 'ar' },
          { text: 'عندي وجع، ممكن تنادي الدكتور', label: 'Call doctor', language: 'ar' },
        ],
      };
    }
    if (/دكتور|دوا|علاج|ممرضة|مسكن/.test(cleaned)) {
      return {
        detected_language: 'ar',
        replies: [
          { text: 'محتاج الدكتور يبص عليا دلوقتي', label: 'Need doctor', language: 'ar' },
          { text: 'أيوه، ميعاد الدوا جه', label: 'Medicine time', language: 'ar' },
          { text: 'أنا مرتاح دلوقتي، شكراً', label: 'All good', language: 'ar' },
        ],
      };
    }
    return {
      detected_language: 'ar',
      replies: [
        { text: 'أيوه، موافق جداً', label: 'Yes', language: 'ar' },
        { text: 'لأ، خليها بعدين لو سمحت', label: 'Later', language: 'ar' },
        { text: 'ممكن توضحلي تاني؟', label: 'Repeat please', language: 'ar' },
      ],
    };
  }

  if (/tea|coffee|drink|water|juice/.test(lower)) {
    return {
      detected_language: 'en',
      replies: [
        { text: 'Light tea, please.', label: 'Tea', language: 'en' },
        { text: 'Just a glass of water, thank you.', label: 'Water', language: 'en' },
        { text: 'No thank you, maybe later.', label: 'Later', language: 'en' },
      ],
    };
  }
  if (/pain|feel|how are you|okay|hurt|tired/.test(lower)) {
    return {
      detected_language: 'en',
      replies: [
        { text: 'I am feeling much better, thank you.', label: 'Feeling good', language: 'en' },
        { text: 'I am a bit tired and need some rest.', label: 'Need rest', language: 'en' },
        { text: 'I have some pain, please call the doctor.', label: 'Call doctor', language: 'en' },
      ],
    };
  }
  if (/eat|food|hungry|lunch|dinner|breakfast/.test(lower)) {
    return {
      detected_language: 'en',
      replies: [
        { text: 'Yes, something light would be great.', label: 'Light meal', language: 'en' },
        { text: 'Warm soup, please.', label: 'Soup', language: 'en' },
        { text: 'Not hungry right now, thank you.', label: 'Not now', language: 'en' },
      ],
    };
  }
  return {
    detected_language: 'en',
    replies: [
      { text: 'Yes, please.', label: 'Yes', language: 'en' },
      { text: 'No thank you, maybe later.', label: 'No / Later', language: 'en' },
      { text: 'Could you please repeat that?', label: 'Clarify', language: 'en' },
    ],
  };
}
