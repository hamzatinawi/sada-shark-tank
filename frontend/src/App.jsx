import React, { useCallback, useEffect, useState } from 'react';
import {
  MessageSquareText,
  Mic,
  ShieldCheck,
  UploadCloud,
} from 'lucide-react';
import SadaLogo from './components/SadaLogo';
import VoiceVaultTab from './components/VoiceVaultTab';
import LiveRescueTab from './components/LiveRescueTab';
import InstantSpeakTab from './components/InstantSpeakTab';
import { playAudioUrl } from './utils/audio';

const TABS = [
  {
    id: 'vault',
    label: '1. Voice Vault',
    subtitle: 'WhatsApp Rescue',
    icon: UploadCloud,
  },
  {
    id: 'rescue',
    label: '2. Live Voice Rescue',
    subtitle: 'Main Stage Demo',
    icon: Mic,
  },
  {
    id: 'speak',
    label: '3. Instant Speak & Board',
    subtitle: 'Judge Interaction',
    icon: MessageSquareText,
  },
];

export default function App() {
  const [activeTab, setActiveTab] = useState('rescue');
  const [isDemoMode, setIsDemoMode] = useState(false);
  const [backendEngine, setBackendEngine] = useState('local_tts');
  const [activeProfile, setActiveProfile] = useState('hamza-demo');
  const [activePlayback, setActivePlayback] = useState(null);

  // Detect backend availability automatically on load
  useEffect(() => {
    let cancelled = false;
    fetch('/api/health')
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (!cancelled && data && data.status === 'ok') {
          setBackendEngine(data.engine || 'local_tts');
          setIsDemoMode(false);
        } else if (!cancelled) {
          setIsDemoMode(true);
        }
      })
      .catch(() => {
        if (!cancelled) setIsDemoMode(true);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const playBeforeClip = useCallback(() => {
    setActivePlayback('before');
    playAudioUrl('/backup-audio/before_robotic.mp3', {
      onEnd: () => setActivePlayback(null),
      onError: () => setActivePlayback(null),
    });
  }, []);

  const playAfterClip = useCallback((url = '/backup-audio/after_restored.mp3') => {
    setActivePlayback('after');
    playAudioUrl(url, {
      onEnd: () => setActivePlayback(null),
      onError: () => setActivePlayback(null),
    });
  }, []);

  const playJudgeClip = useCallback(() => {
    setActivePlayback('judge');
    playAudioUrl('/backup-audio/judge_demo.mp3', {
      onEnd: () => setActivePlayback(null),
      onError: () => setActivePlayback(null),
    });
  }, []);

  // Global stage keyboard shortcuts:
  // Ctrl+Shift+D -> instant toggle between LIVE API and DEMO MODE (Offline Backup)
  // 1 -> Before/Robotic | 2 -> After/Restored | 3 -> Judge Greeting
  useEffect(() => {
    const handleKeyDown = (e) => {
      if (e.ctrlKey && e.shiftKey && e.key.toLowerCase() === 'd') {
        e.preventDefault();
        setIsDemoMode((prev) => !prev);
        return;
      }

      const tag = (e.target?.tagName || '').toLowerCase();
      if (tag === 'input' || tag === 'textarea' || e.target?.isContentEditable) {
        return;
      }

      if (e.key === '1') {
        e.preventDefault();
        playBeforeClip();
      } else if (e.key === '2') {
        e.preventDefault();
        playAfterClip('/backup-audio/after_restored.mp3');
      } else if (e.key === '3') {
        e.preventDefault();
        playJudgeClip();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [playBeforeClip, playAfterClip, playJudgeClip]);

  return (
    <div className="min-h-screen bg-[#0B1B2B] text-slate-100 flex flex-col">
      {/* Header Trust Bar */}
      <header className="border-b border-slate-800/90 bg-[#0F2A44]/85 backdrop-blur-md sticky top-0 z-20">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-3.5 flex flex-wrap items-center justify-between gap-4">
          <SadaLogo size={46} />

          <div className="flex flex-wrap items-center gap-3">
            <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-[#0B1B2B] border border-[#0EA5A4]/45 text-xs font-semibold text-[#EEF8F8]">
              <ShieldCheck className="w-4 h-4 text-[#22D3EE]" />
              <span>Consent Verified • Watermarked Audio</span>
            </div>

            <div className="hidden sm:inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-[#11263B] border border-slate-700 text-xs text-slate-200">
              <span className="w-2 h-2 rounded-full bg-[#0EA5A4]" />
              <span>Profile: Hamza - Demo Profile</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-6">
        {/* 3 Stage Tabs */}
        <nav className="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-6">
          {TABS.map((tab) => {
            const Icon = tab.icon;
            const active = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveTab(tab.id)}
                className={`rounded-2xl px-5 py-3.5 border text-left transition flex items-center gap-3.5 ${
                  active
                    ? 'bg-[#0F2A44] border-[#22D3EE] shadow-[0_0_20px_rgba(34,211,238,0.16)]'
                    : 'bg-[#0F2A44]/50 border-slate-800 hover:border-slate-600 text-slate-300'
                }`}
              >
                <div
                  className={`w-10 h-10 rounded-xl flex items-center justify-center shrink-0 ${
                    active ? 'bg-[#0EA5A4]/25 text-[#22D3EE]' : 'bg-[#0B1B2B] text-slate-400'
                  }`}
                >
                  <Icon className="w-5 h-5" />
                </div>
                <div>
                  <div
                    className={`font-bold text-sm sm:text-base ${
                      active ? 'text-white' : 'text-slate-200'
                    }`}
                  >
                    {tab.label}
                  </div>
                  <div className="text-xs text-slate-400">{tab.subtitle}</div>
                </div>
              </button>
            );
          })}
        </nav>

        {/* Active Tab View */}
        {activeTab === 'vault' && (
          <VoiceVaultTab
            isDemoMode={isDemoMode}
            activeProfile={activeProfile}
            onSelectProfile={setActiveProfile}
            onProfileReady={() => {}}
          />
        )}

        {activeTab === 'rescue' && (
          <LiveRescueTab
            isDemoMode={isDemoMode}
            activePlayback={activePlayback}
            onPlayBefore={playBeforeClip}
            onPlayAfter={playAfterClip}
            onPlaybackChange={setActivePlayback}
          />
        )}

        {activeTab === 'speak' && (
          <InstantSpeakTab
            isDemoMode={isDemoMode}
            onPlaybackChange={setActivePlayback}
          />
        )}
      </main>

      {/* Discreet Footer with Almost-Invisible Failsafe Mode Toggle */}
      <footer className="border-t border-slate-800/60 py-3 px-6">
        <div className="max-w-6xl mx-auto flex items-center justify-between text-[11px] text-slate-600">
          <span>Sada (صدى) • Human • Instant • Arabic-First</span>

          <button
            type="button"
            onClick={() => setIsDemoMode((prev) => !prev)}
            title="Shortcut: Ctrl+Shift+D (Toggle Live API vs Offline Demo Backup)"
            className="opacity-35 hover:opacity-90 transition flex items-center gap-1.5 text-[11px] text-slate-400 select-none"
          >
            <span
              className={`w-1.5 h-1.5 rounded-full ${
                isDemoMode ? 'bg-amber-400/80' : 'bg-emerald-400/80'
              }`}
            />
            <span>
              {isDemoMode
                ? 'DEMO MODE (Offline Backup)'
                : backendEngine === 'elevenlabs'
                  ? 'LIVE API (ElevenLabs)'
                  : 'LIVE API (Local Voice Engine)'}
            </span>
          </button>
        </div>
      </footer>
    </div>
  );
}
