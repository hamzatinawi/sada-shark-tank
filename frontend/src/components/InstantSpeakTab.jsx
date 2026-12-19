import React, { useState } from 'react';
import {
  MessageSquareText,
  Send,
  Sparkles,
  Volume2,
  Wand2,
} from 'lucide-react';
import {
  QUICK_PHRASES,
  generateOfflineSmartReplies,
  hasArabicText,
  matchExactBackupUrl,
  playAudioUrl,
  speakWithBrowserFallback,
  stopActiveAudio,
  waitMs,
} from '../utils/audio';

const SAMPLE_JUDGE_PROMPTS = [
  'أهلاً بيكم في شارك تانك، أنا صوت حمزة الحقيقي مع صدى',
  'ألف سلامة عليك، أنا كويس ومبسوط إني بكلمكم بصوتي',
  'Hello Sharks, this is Hamza speaking with his real voice through Sada.',
];

const SAMPLE_QUESTIONS = [
  'تحب تشرب شاي ولا قهوة؟',
  'عامل إيه النهارده؟ حاسس بوجع؟',
  'Would you like tea or coffee?',
];

export default function InstantSpeakTab({ isDemoMode, onPlaybackChange }) {
  const [text, setText] = useState('أهلاً بيكم في شارك تانك، أنا صوت حمزة الحقيقي مع صدى');
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [activePhraseId, setActivePhraseId] = useState(null);
  const [statusLine, setStatusLine] = useState(
    'Type any Arabic or English sentence and click Speak, or tap any reply button.'
  );

  // Smart Reply state
  const [questionInput, setQuestionInput] = useState('تحب تشرب شاي ولا قهوة؟');
  const [smartReplies, setSmartReplies] = useState([
    { text: 'شاي خفيف من فضلك', label: 'Tea', language: 'ar' },
    { text: 'قهوة سادة لو سمحت', label: 'Coffee', language: 'ar' },
    { text: 'كوباية مية بس، شكراً', label: 'Just water', language: 'ar' },
  ]);
  const [loadingReplies, setLoadingReplies] = useState(false);

  const playExactOfflineOrBrowser = (cleanText, explicitBackupUrl) => {
    const exactUrl = explicitBackupUrl || matchExactBackupUrl(cleanText);
    if (exactUrl) {
      playAudioUrl(exactUrl, {
        onStart: () => setStatusLine(`Speaking: "${cleanText}"`),
        onEnd: () => {
          setIsSpeaking(false);
          setActivePhraseId(null);
          onPlaybackChange(null);
          setStatusLine('Finished speaking.');
        },
        onError: () => {
          setIsSpeaking(false);
          setActivePhraseId(null);
          onPlaybackChange(null);
        },
      });
      return;
    }

    // Speak the EXACT arbitrary sentence offline via browser speech synthesis
    const started = speakWithBrowserFallback(cleanText, {
      onStart: () => setStatusLine(`Speaking offline: "${cleanText}"`),
      onEnd: () => {
        setIsSpeaking(false);
        setActivePhraseId(null);
        onPlaybackChange(null);
        setStatusLine('Finished speaking.');
      },
      onError: () => {
        setIsSpeaking(false);
        setActivePhraseId(null);
        onPlaybackChange(null);
        setStatusLine('Offline speech unavailable for custom text.');
      },
    });
    if (!started) {
      setIsSpeaking(false);
      setActivePhraseId(null);
      onPlaybackChange(null);
    }
  };

  const speakText = async (spokenText, { phraseId = null, explicitBackupUrl = null } = {}) => {
    const clean = (spokenText || '').trim();
    if (!clean) return;

    stopActiveAudio();
    setIsSpeaking(true);
    setActivePhraseId(phraseId);
    onPlaybackChange('speak');
    setStatusLine(`Speaking: "${clean}"...`);

    // Only skip the live backend if user manually forced Offline Demo Mode
    if (isDemoMode) {
      await waitMs(phraseId ? 250 : 500);
      playExactOfflineOrBrowser(clean, explicitBackupUrl);
      return;
    }

    try {
      const res = await fetch('/api/text-to-speech', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: clean }),
      });
      if (!res.ok) throw new Error('TTS request failed');

      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const modeHeader = res.headers.get('X-Sada-Mode') || 'live';
      playAudioUrl(url, {
        onStart: () =>
          setStatusLine(
            modeHeader === 'elevenlabs'
              ? 'Live cloned voice playing (Consent Verified • Watermarked).'
              : `Speaking "${clean}" (Consent Verified • Watermarked).`
          ),
        onEnd: () => {
          URL.revokeObjectURL(url);
          setIsSpeaking(false);
          setActivePhraseId(null);
          onPlaybackChange(null);
          setStatusLine('Finished speaking.');
        },
        onError: () => {
          URL.revokeObjectURL(url);
          setIsSpeaking(false);
          setActivePhraseId(null);
          onPlaybackChange(null);
        },
      });
    } catch {
      // Smooth fallback: NEVER play an unrelated sentence!
      playExactOfflineOrBrowser(clean, explicitBackupUrl);
    }
  };

  const fetchSmartReplies = async (promptText) => {
    const query = (promptText ?? questionInput).trim();
    if (!query) return;
    setLoadingReplies(true);

    if (isDemoMode) {
      await waitMs(200);
      const local = generateOfflineSmartReplies(query);
      setSmartReplies(local.replies);
      setLoadingReplies(false);
      return;
    }

    try {
      const res = await fetch('/api/smart-replies', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ prompt: query }),
      });
      if (!res.ok) throw new Error('Offline fallback');
      const data = await res.json();
      setSmartReplies(data.replies || []);
    } catch {
      const local = generateOfflineSmartReplies(query);
      setSmartReplies(local.replies);
    } finally {
      setLoadingReplies(false);
    }
  };

  const inputIsArabic = hasArabicText(text);
  const questionIsArabic = hasArabicText(questionInput);

  return (
    <div className="space-y-6">
      {/* Live Judge Sentence Box */}
      <div className="rounded-2xl bg-[#0F2A44] border border-slate-700/70 p-6 shadow-xl">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <h2 className="text-xl font-bold text-white flex items-center gap-2">
              <MessageSquareText className="w-5 h-5 text-[#22D3EE]" />
              Instant Speak (Live Judge Test)
            </h2>
            <p className="text-sm text-slate-300 mt-0.5">
              Type any Arabic or English sentence and click Speak to hear those exact words right
              away.
            </p>
          </div>
          <span className="text-xs text-slate-400">Shortcut: Key 3 for Greeting</span>
        </div>

        <div className="flex flex-col md:flex-row gap-3">
          <textarea
            rows={2}
            value={text}
            onChange={(e) => setText(e.target.value)}
            dir={inputIsArabic ? 'rtl' : 'ltr'}
            placeholder="اكتب أي جملة بالعربي أو الإنجليزي..."
            className={`flex-1 rounded-xl bg-[#0B1B2B] border border-slate-600 focus:border-[#22D3EE] focus:ring-2 focus:ring-[#22D3EE]/30 px-4 py-3.5 text-lg text-white placeholder-slate-500 outline-none resize-none ${
              inputIsArabic ? 'font-arabic text-xl font-semibold' : ''
            }`}
          />
          <button
            type="button"
            disabled={isSpeaking || !text.trim()}
            onClick={() => speakText(text)}
            className="md:w-44 py-4 px-6 rounded-xl bg-[#0EA5A4] hover:bg-[#13b8b7] disabled:opacity-60 text-[#071522] font-extrabold text-lg transition flex items-center justify-center gap-2 shadow-lg shadow-[#0EA5A4]/25 shrink-0"
          >
            <Volume2 className="w-6 h-6" />
            {isSpeaking && !activePhraseId ? 'Speaking...' : 'Speak'}
          </button>
        </div>

        {/* Animated processing indicator */}
        <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap gap-2">
            {SAMPLE_JUDGE_PROMPTS.map((sample, i) => (
              <button
                key={i}
                type="button"
                onClick={() => setText(sample)}
                className="text-xs px-3 py-1.5 rounded-lg bg-[#0B1B2B] hover:bg-[#11263B] border border-slate-700 text-slate-300 transition truncate max-w-[260px]"
              >
                Sample {i + 1}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2 text-xs text-slate-300">
            {isSpeaking && (
              <span className="inline-flex items-end gap-0.5 h-4">
                {[0, 1, 2, 3].map((bar) => (
                  <span
                    key={bar}
                    style={{ animationDelay: `${bar * 120}ms` }}
                    className="w-1 h-full bg-[#22D3EE] rounded-full animate-wave-bar"
                  />
                ))}
              </span>
            )}
            <span>{statusLine}</span>
          </div>
        </div>
      </div>

      {/* Bottom grid: 4 Large One-Tap Arabic Buttons + AI Smart Reply */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Quick Phrase Board */}
        <div className="lg:col-span-7 rounded-2xl bg-[#0F2A44] border border-slate-700/70 p-6 shadow-xl">
          <h3 className="text-lg font-bold text-white mb-1">One-Tap Daily Arabic Board</h3>
          <p className="text-xs text-slate-300 mb-4">
            Large high-contrast buttons cached on-device for instant everyday communication.
          </p>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {QUICK_PHRASES.map((phrase) => {
              const playing = activePhraseId === phrase.id;
              return (
                <button
                  key={phrase.id}
                  type="button"
                  onClick={() =>
                    speakText(phrase.arabic, {
                      phraseId: phrase.id,
                      explicitBackupUrl: phrase.backupUrl,
                    })
                  }
                  className={`group rounded-2xl p-5 border text-right transition flex flex-col justify-between min-h-[116px] ${
                    playing
                      ? 'bg-[#0EA5A4]/20 border-[#22D3EE] ring-2 ring-[#22D3EE]/35'
                      : 'bg-[#0B1B2B] hover:bg-[#11263B] border-slate-700 hover:border-[#0EA5A4]'
                  }`}
                >
                  <div className="w-full flex items-center justify-between">
                    <span className="text-xs text-slate-400 font-medium">{phrase.english}</span>
                    <Volume2
                      className={`w-5 h-5 transition ${
                        playing
                          ? 'text-[#22D3EE] scale-110'
                          : 'text-[#0EA5A4] group-hover:text-[#22D3EE]'
                      }`}
                    />
                  </div>
                  <span
                    dir="rtl"
                    className="font-arabic text-2xl sm:text-3xl font-extrabold text-white mt-3 block"
                  >
                    {phrase.arabic}
                  </span>
                </button>
              );
            })}
          </div>
        </div>

        {/* AI Smart Reply Assistant */}
        <div className="lg:col-span-5 rounded-2xl bg-[#0F2A44] border border-slate-700/70 p-6 shadow-xl flex flex-col justify-between">
          <div>
            <h3 className="text-lg font-bold text-white flex items-center gap-2 mb-1">
              <Wand2 className="w-5 h-5 text-[#22D3EE]" />
              AI Smart Reply
            </h3>
            <p className="text-xs text-slate-300 mb-4">
              Enter what someone asked the patient. Tap one of 3 natural replies to speak it
              instantly.
            </p>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                fetchSmartReplies(questionInput);
              }}
              className="flex gap-2 mb-3"
            >
              <input
                type="text"
                value={questionInput}
                onChange={(e) => setQuestionInput(e.target.value)}
                dir={questionIsArabic ? 'rtl' : 'ltr'}
                placeholder="تحب تشرب شاي ولا قهوة؟"
                className={`flex-1 rounded-xl bg-[#0B1B2B] border border-slate-600 focus:border-[#22D3EE] px-3.5 py-2.5 text-sm text-white outline-none ${
                  questionIsArabic ? 'font-arabic text-base font-semibold' : ''
                }`}
              />
              <button
                type="submit"
                disabled={loadingReplies}
                className="px-4 py-2.5 rounded-xl bg-[#11263B] hover:bg-[#173654] border border-[#0EA5A4]/60 text-[#22D3EE] font-semibold text-sm flex items-center gap-1.5 transition shrink-0"
              >
                <Send className="w-4 h-4" />
                Suggest
              </button>
            </form>

            {/* Quick question chips */}
            <div className="flex flex-wrap gap-1.5 mb-4">
              {SAMPLE_QUESTIONS.map((q, idx) => (
                <button
                  key={idx}
                  type="button"
                  onClick={() => {
                    setQuestionInput(q);
                    fetchSmartReplies(q);
                  }}
                  className="text-[11px] px-2.5 py-1 rounded-full bg-[#0B1B2B] hover:bg-slate-800 border border-slate-700 text-slate-300 transition"
                >
                  {q}
                </button>
              ))}
            </div>

            {/* 3 Suggested Reply Cards */}
            <div className="space-y-2.5">
              {smartReplies.map((option, idx) => {
                const ar = option.language === 'ar' || hasArabicText(option.text);
                return (
                  <button
                    key={`${option.text}-${idx}`}
                    type="button"
                    onClick={() => {
                      setText(option.text);
                      speakText(option.text);
                    }}
                    className="w-full p-3.5 rounded-xl bg-[#0B1B2B] hover:bg-[#11263B] border border-[#0EA5A4]/40 hover:border-[#22D3EE] transition flex items-center justify-between gap-3 group"
                  >
                    <span className="text-[11px] font-semibold uppercase tracking-wide px-2 py-0.5 rounded bg-[#0EA5A4]/15 text-[#22D3EE] shrink-0">
                      {option.label}
                    </span>
                    <span
                      dir={ar ? 'rtl' : 'ltr'}
                      className={`flex-1 text-white font-bold ${
                        ar ? 'font-arabic text-lg text-right' : 'text-sm text-left'
                      }`}
                    >
                      {option.text}
                    </span>
                    <Sparkles className="w-4 h-4 text-[#0EA5A4] group-hover:text-[#22D3EE] shrink-0" />
                  </button>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
