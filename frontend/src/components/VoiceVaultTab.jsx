import React, { useState } from 'react';
import {
  CheckCircle2,
  FileAudio,
  Lock,
  Play,
  ShieldCheck,
  Sparkles,
  Upload,
  UserCheck,
  Waves,
  X,
} from 'lucide-react';
import { playAudioUrl, waitMs } from '../utils/audio';

const SAMPLE_WHATSAPP_FILES = [
  { id: 'sample-1', name: 'PTT-20250914-WA0012.ogg', sizeKb: 84.2, file: null, previewUrl: '/backup-audio/after_restored.mp3', uploaded: false },
  { id: 'sample-2', name: 'PTT-20251102-WA0041.ogg', sizeKb: 112.6, file: null, previewUrl: '/backup-audio/phrase_ok.mp3', uploaded: false },
  { id: 'sample-3', name: 'PTT-20260119-WA0007.ogg', sizeKb: 96.4, file: null, previewUrl: '/backup-audio/phrase_thanks.mp3', uploaded: false },
];

const ACCEPTED_EXT_RE = /\.(ogg|opus|mp3|wav|m4a|aac|mp4|webm|flac|amr|3gp|wma)$/i;

const PIPELINE_STEPS = [
  {
    id: 1,
    title: 'Noise Cleanup',
    desc: 'Removes street noise, room echo, and WhatsApp compression.',
    icon: Waves,
  },
  {
    id: 2,
    title: 'Voiceprint Build',
    desc: 'Maps natural Egyptian Arabic tone, rhythm, and warmth.',
    icon: Sparkles,
  },
  {
    id: 3,
    title: 'Encrypted Vault',
    desc: 'Locks voice profile with verified consent and invisible watermark.',
    icon: Lock,
  },
];

export default function VoiceVaultTab({
  isDemoMode,
  activeProfile,
  onSelectProfile,
  onProfileReady,
}) {
  const [selectedFiles, setSelectedFiles] = useState([]);
  const [consentVerified, setConsentVerified] = useState(true);
  const [isDragging, setIsDragging] = useState(false);
  const [activeStep, setActiveStep] = useState(3);
  const [isProcessing, setIsProcessing] = useState(false);
  const [watermarkId, setWatermarkId] = useState('SADA-WM-8F24C91A');
  const [uploadError, setUploadError] = useState('');
  const [statusMessage, setStatusMessage] = useState(
    'Hamza - Demo Profile is built and ready for Live Voice Rescue.'
  );

  const handleFilesAdded = (fileList) => {
    setUploadError('');
    const incoming = Array.from(fileList || []);
    if (!incoming.length) return;

    const valid = incoming.filter(
      (f) => ACCEPTED_EXT_RE.test(f.name) || (f.type && f.type.startsWith('audio/'))
    );
    if (!valid.length) {
      setUploadError(
        `Unsupported file format (${incoming[0].name}). Choose an audio file (.ogg, .mp3, .wav, .m4a, .aac, .opus).`
      );
      return;
    }

    const mapped = valid.map((f, idx) => ({
      id: `${Date.now()}-${idx}-${f.name}`,
      name: f.name,
      sizeKb: Math.max(0.1, Math.round((f.size / 1024) * 10) / 10),
      file: f,
      previewUrl: URL.createObjectURL(f),
      uploaded: false,
    }));

    setSelectedFiles((prev) => {
      // Replace sample placeholders when user drops their own real files
      const realExisting = prev.filter((item) => item.file !== null);
      return [...realExisting, ...mapped];
    });
    setActiveStep(0);
    setStatusMessage(
      `${valid.length} voice file(s) added. Click "Build Voice Profile" to upload and process.`
    );
  };

  const removeFile = (id) => {
    setSelectedFiles((prev) => {
      const target = prev.find((item) => item.id === id);
      if (target?.file && target.previewUrl?.startsWith('blob:')) {
        URL.revokeObjectURL(target.previewUrl);
      }
      return prev.filter((item) => item.id !== id);
    });
  };

  const handleLoadSamples = () => {
    setUploadError('');
    setSelectedFiles(SAMPLE_WHATSAPP_FILES);
    setActiveStep(0);
    setStatusMessage('Loaded 3 sample WhatsApp voice notes. Click "Build Voice Profile" to run.');
  };

  const runPipeline = async () => {
    setUploadError('');
    if (!consentVerified) {
      setUploadError('Consent verification is required before building a voice profile.');
      return;
    }

    const filesToUse = selectedFiles.length ? selectedFiles : SAMPLE_WHATSAPP_FILES;
    if (!selectedFiles.length) {
      setSelectedFiles(SAMPLE_WHATSAPP_FILES);
    }

    setIsProcessing(true);
    setActiveStep(1);
    setStatusMessage('Step 1 of 3: Uploading and cleaning background noise...');

    const realFiles = filesToUse.filter((item) => item.file !== null).map((item) => item.file);
    let serverWatermark = null;
    let uploadedToBackend = false;

    if (!isDemoMode && realFiles.length > 0) {
      try {
        const formData = new FormData();
        realFiles.forEach((f) => formData.append('files', f));
        formData.append('consent_verified', String(consentVerified));
        formData.append('profile_name', 'Hamza - Demo Profile');
        const res = await fetch('/api/voice-vault/process', {
          method: 'POST',
          body: formData,
        });
        if (!res.ok) {
          const errData = await res.json().catch(() => ({}));
          throw new Error(errData.detail || `Upload failed (HTTP ${res.status})`);
        }
        const data = await res.json();
        serverWatermark = data.watermark_id;
        uploadedToBackend = true;
      } catch (err) {
        setUploadError(err.message || 'Could not reach backend server; running local vault mode.');
      }
    } else {
      await waitMs(400);
    }

    setActiveStep(2);
    setStatusMessage('Step 2 of 3: Building Egyptian Arabic voiceprint...');
    await waitMs(420);

    setActiveStep(3);
    setStatusMessage('Step 3 of 3: Encrypting profile and embedding digital watermark...');
    await waitMs(380);

    setSelectedFiles((prev) => prev.map((item) => ({ ...item, uploaded: true })));
    setWatermarkId(serverWatermark || 'SADA-WM-8F24C91A');
    setIsProcessing(false);
    onSelectProfile('hamza-demo');
    setStatusMessage(
      uploadedToBackend
        ? `Uploaded & processed ${filesToUse.length} real voice note(s) to Vault! Active profile: Hamza - Demo Profile.`
        : `Done! Processed ${filesToUse.length} voice note(s). Active profile: Hamza - Demo Profile.`
    );
    if (onProfileReady) onProfileReady();
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
      {/* Left column: Upload & Consent */}
      <div className="lg:col-span-7 space-y-5">
        <div className="rounded-2xl bg-[#0F2A44] border border-slate-700/70 p-6 shadow-xl">
          <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
            <div>
              <h2 className="text-xl font-bold text-white">WhatsApp Voice Rescue</h2>
              <p className="text-sm text-slate-300 mt-0.5">
                Upload 3 to 5 old WhatsApp voice notes (.ogg, .opus, .mp3, .wav, .m4a) or record 60
                seconds early.
              </p>
            </div>
            <button
              type="button"
              onClick={handleLoadSamples}
              className="px-3.5 py-2 rounded-xl bg-[#11263B] hover:bg-[#163350] border border-[#0EA5A4]/50 text-xs font-semibold text-[#22D3EE] transition"
            >
              Load 3 Sample Notes
            </button>
          </div>

          {/* Native accessible label dropzone so clicking ALWAYS opens the OS file picker */}
          <label
            htmlFor="sada-voice-upload"
            onDragOver={(e) => {
              e.preventDefault();
              setIsDragging(true);
            }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={(e) => {
              e.preventDefault();
              setIsDragging(false);
              handleFilesAdded(e.dataTransfer.files);
            }}
            className={`block cursor-pointer rounded-xl border-2 border-dashed p-7 text-center transition ${
              isDragging
                ? 'border-[#22D3EE] bg-[#0EA5A4]/15'
                : 'border-slate-600 hover:border-[#0EA5A4] bg-[#0B1B2B]/60'
            }`}
          >
            <input
              id="sada-voice-upload"
              type="file"
              accept="audio/*,.ogg,.opus,.mp3,.wav,.m4a,.aac,.mp4,.webm,.flac,.amr,.3gp,.wma"
              multiple
              className="sr-only"
              onChange={(e) => {
                handleFilesAdded(e.target.files);
                e.target.value = '';
              }}
            />
            <div className="mx-auto w-12 h-12 rounded-full bg-[#0EA5A4]/20 flex items-center justify-center mb-3">
              <Upload className="w-6 h-6 text-[#22D3EE]" />
            </div>
            <p className="text-base font-semibold text-white">
              Click to choose or drag &amp; drop voice notes here
            </p>
            <p className="text-xs text-slate-400 mt-1">
              Supports WhatsApp .ogg / .opus, .mp3, .wav, .m4a, .aac • 100% software
            </p>
            <span className="mt-3 inline-block px-4 py-1.5 rounded-lg bg-[#0EA5A4]/20 border border-[#0EA5A4]/60 text-xs font-bold text-[#22D3EE]">
              Browse Audio Files
            </span>
          </label>

          {uploadError && (
            <div className="mt-3 px-4 py-2.5 rounded-xl bg-rose-500/15 border border-rose-500/50 text-xs text-rose-200">
              {uploadError}
            </div>
          )}

          {/* Queued / uploaded files list with play preview */}
          {selectedFiles.length > 0 && (
            <div className="mt-4 space-y-2">
              {selectedFiles.map((file) => (
                <div
                  key={file.id}
                  className="flex items-center justify-between gap-2 px-3.5 py-2.5 rounded-xl bg-[#0B1B2B] border border-slate-700/70 text-sm"
                >
                  <div className="flex items-center gap-2.5 min-w-0">
                    <FileAudio className="w-4 h-4 text-[#0EA5A4] shrink-0" />
                    <span className="text-slate-100 font-medium truncate">{file.name}</span>
                    {file.uploaded && (
                      <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-[#0EA5A4]/20 text-[#22D3EE] shrink-0">
                        Uploaded
                      </span>
                    )}
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <span className="text-xs text-slate-400">{file.sizeKb} KB</span>
                    {file.previewUrl && (
                      <button
                        type="button"
                        title="Play voice note preview"
                        onClick={() => playAudioUrl(file.previewUrl)}
                        className="p-1.5 rounded-lg bg-[#11263B] hover:bg-[#193857] text-[#22D3EE] transition"
                      >
                        <Play className="w-3.5 h-3.5 fill-current" />
                      </button>
                    )}
                    <button
                      type="button"
                      title="Remove file"
                      onClick={() => removeFile(file.id)}
                      className="p-1.5 rounded-lg bg-slate-800/80 hover:bg-rose-600/30 text-slate-400 hover:text-rose-200 transition"
                    >
                      <X className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Consent Verification Toggle */}
          <label className="mt-5 flex items-start gap-3 p-4 rounded-xl bg-[#0B1B2B]/90 border border-[#0EA5A4]/35 cursor-pointer select-none">
            <input
              type="checkbox"
              checked={consentVerified}
              onChange={(e) => setConsentVerified(e.target.checked)}
              className="mt-1 h-5 w-5 rounded border-slate-500 text-[#0EA5A4] focus:ring-[#22D3EE] accent-[#0EA5A4]"
            />
            <div className="text-sm">
              <div className="font-semibold text-white flex items-center gap-2">
                <ShieldCheck className="w-4 h-4 text-[#22D3EE]" />
                Consent Verified (Safety Gate)
              </div>
              <p className="text-xs text-slate-300 mt-0.5 leading-relaxed">
                Confirmed by live speaker consent before surgery, or verified hospital and family
                approval for sudden voice loss. All generated audio carries an invisible digital
                watermark.
              </p>
            </div>
          </label>

          {/* Action button */}
          <div className="mt-5 flex flex-wrap items-center justify-between gap-4">
            <button
              type="button"
              disabled={isProcessing || !consentVerified}
              onClick={runPipeline}
              className="px-6 py-3.5 rounded-xl bg-[#0EA5A4] hover:bg-[#12b8b7] disabled:opacity-50 disabled:cursor-not-allowed text-[#071522] font-bold text-base shadow-lg shadow-[#0EA5A4]/25 transition flex items-center gap-2"
            >
              <Sparkles className="w-5 h-5" />
              {isProcessing ? 'Uploading & Processing...' : 'Build Voice Profile'}
            </button>
            <span className="text-xs text-slate-300">{statusMessage}</span>
          </div>
        </div>
      </div>

      {/* Right column: 3-step pipeline + active profile selector */}
      <div className="lg:col-span-5 space-y-5">
        {/* 3-step animated pipeline */}
        <div className="rounded-2xl bg-[#0F2A44] border border-slate-700/70 p-6 shadow-xl">
          <h3 className="text-base font-bold text-white mb-4">Voice Vault Pipeline</h3>
          <div className="space-y-3.5">
            {PIPELINE_STEPS.map((step) => {
              const Icon = step.icon;
              const completed = activeStep >= step.id && (!isProcessing || activeStep > step.id);
              const current = isProcessing && activeStep === step.id;
              return (
                <div
                  key={step.id}
                  className={`flex items-start gap-3.5 p-3.5 rounded-xl border transition ${
                    current
                      ? 'bg-[#0EA5A4]/15 border-[#22D3EE] shadow-[0_0_16px_rgba(34,211,238,0.18)]'
                      : completed
                        ? 'bg-[#0B1B2B]/90 border-[#0EA5A4]/50'
                        : 'bg-[#0B1B2B]/50 border-slate-700/60 opacity-75'
                  }`}
                >
                  <div
                    className={`w-9 h-9 rounded-lg flex items-center justify-center shrink-0 ${
                      completed || current
                        ? 'bg-[#0EA5A4]/25 text-[#22D3EE]'
                        : 'bg-slate-800 text-slate-400'
                    }`}
                  >
                    {completed ? (
                      <CheckCircle2 className="w-5 h-5 text-[#22D3EE]" />
                    ) : (
                      <Icon className="w-5 h-5" />
                    )}
                  </div>
                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-bold text-white">{step.title}</span>
                      {current && (
                        <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-[#22D3EE]/20 text-[#22D3EE]">
                          Running
                        </span>
                      )}
                      {completed && (
                        <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-[#0EA5A4]/20 text-[#0EA5A4]">
                          Ready
                        </span>
                      )}
                    </div>
                    <p className="text-xs text-slate-300 mt-0.5">{step.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Active Profile Selector */}
        <div className="rounded-2xl bg-[#0F2A44] border border-slate-700/70 p-6 shadow-xl">
          <h3 className="text-base font-bold text-white mb-3">Active Voice Profile</h3>
          <div className="space-y-3">
            <button
              type="button"
              onClick={() => onSelectProfile('hamza-demo')}
              className={`w-full text-left p-4 rounded-xl border transition flex items-center justify-between ${
                activeProfile === 'hamza-demo'
                  ? 'bg-[#11263B] border-[#22D3EE] ring-1 ring-[#22D3EE]/40'
                  : 'bg-[#0B1B2B] border-slate-700 hover:border-slate-500'
              }`}
            >
              <div className="flex items-center gap-3">
                <div className="w-11 h-11 rounded-full bg-[#0EA5A4]/25 border border-[#0EA5A4]/60 flex items-center justify-center">
                  <UserCheck className="w-5 h-5 text-[#22D3EE]" />
                </div>
                <div>
                  <div className="font-bold text-white text-base">Hamza - Demo Profile</div>
                  <div className="text-xs text-slate-300 mt-0.5">
                    Egyptian Arabic • Encrypted • ID: {watermarkId}
                  </div>
                </div>
              </div>
              <span className="text-xs font-bold px-2.5 py-1 rounded-full bg-[#0EA5A4]/20 text-[#22D3EE]">
                ACTIVE
              </span>
            </button>

            <div className="p-3.5 rounded-xl bg-[#0B1B2B]/65 border border-slate-700/60 flex items-center justify-between text-xs text-slate-400">
              <span>Pre-Surgery Voice Vault (60-second preventive backup)</span>
              <span className="text-[#0EA5A4] font-semibold">EGP 250 / year</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
