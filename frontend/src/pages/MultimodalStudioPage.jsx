import { useRef, useState } from "react";
import { Camera, Video, Mic, Square, FileText, Sparkles, Upload } from "lucide-react";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";
import DiagnosisResultView from "../components/DiagnosisResultView";

function encodeWavFromFloat32(samples, sampleRate) {
  const buffer = new ArrayBuffer(44 + samples.length * 2);
  const view = new DataView(buffer);
  const writeStr = (offset, str) => {
    for (let i = 0; i < str.length; i++) view.setUint8(offset + i, str.charCodeAt(i));
  };
  writeStr(0, "RIFF");
  view.setUint32(4, 36 + samples.length * 2, true);
  writeStr(8, "WAVE");
  writeStr(12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  writeStr(36, "data");
  view.setUint32(40, samples.length * 2, true);
  let offset = 44;
  for (let i = 0; i < samples.length; i++) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7fff, true);
    offset += 2;
  }
  return new Blob([buffer], { type: "audio/wav" });
}

export default function MultimodalStudioPage() {
  const { farmer } = useAuth();
  const [cropType, setCropType] = useState("Tomato");
  const [language, setLanguage] = useState(farmer?.preferred_language || "en");
  const [imageFile, setImageFile] = useState(null);
  const [imagePreview, setImagePreview] = useState("");
  const [videoFile, setVideoFile] = useState(null);
  const [audioFile, setAudioFile] = useState(null);
  const [soilPdf, setSoilPdf] = useState(null);
  const [transcript, setTranscript] = useState("");
  const [recording, setRecording] = useState(false);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const recorderState = useRef({ stream: null, ctx: null, processor: null, chunks: [], sampleRate: 16000 });

  const startRecording = async () => {
    setError("");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const ctx = new AudioContext({ sampleRate: 16000 });
      const source = ctx.createMediaStreamSource(stream);
      const processor = ctx.createScriptProcessor(4096, 1, 1);
      const chunks = [];
      processor.onaudioprocess = (e) => {
        chunks.push(new Float32Array(e.inputBuffer.getChannelData(0)));
      };
      source.connect(processor);
      processor.connect(ctx.destination);
      recorderState.current = { stream, ctx, processor, chunks, sampleRate: ctx.sampleRate };
      setRecording(true);
    } catch {
      setError("Microphone access denied or unavailable. You can upload an audio file or type symptoms below.");
    }
  };

  const stopRecording = () => {
    const { stream, ctx, processor, chunks, sampleRate } = recorderState.current;
    if (processor) processor.disconnect();
    if (ctx) ctx.close();
    if (stream) stream.getTracks().forEach((t) => t.stop());

    const totalLen = chunks.reduce((acc, c) => acc + c.length, 0);
    const merged = new Float32Array(totalLen);
    let pos = 0;
    for (const c of chunks) {
      merged.set(c, pos);
      pos += c.length;
    }
    const wavBlob = encodeWavFromFloat32(merged, sampleRate);
    const file = new File([wavBlob], `voice_symptom_${Date.now()}.wav`, { type: "audio/wav" });
    setAudioFile(file);
    setRecording(false);
  };

  const handleImageChange = (file) => {
    setImageFile(file || null);
    if (file) setImagePreview(URL.createObjectURL(file));
    else setImagePreview("");
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setResult(null);

    if (!imageFile && !videoFile && !audioFile && !transcript.trim() && !soilPdf) {
      setError("Please provide at least one input: Crop Image, Video, Voice/Symptoms, or Soil Report PDF.");
      return;
    }

    const fd = new FormData();
    fd.append("crop_type", cropType);
    fd.append("language", language);
    if (transcript.trim()) fd.append("transcript", transcript.trim());
    if (imageFile) fd.append("image", imageFile);
    if (videoFile) fd.append("video", videoFile);
    if (audioFile) fd.append("audio", audioFile);
    if (soilPdf) fd.append("soil_pdf", soilPdf);

    setLoading(true);
    try {
      const res = await api.diagnoseMultimodal(fd);
      setResult(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">Multimodal Diagnosis Studio</h1>
        <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
          Combine leaf/pest photos, field video, Kannada/Hindi/English voice notes, and PDF soil reports via our Late-Fusion AI Engine.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="card-surface p-5 sm:p-6 space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 uppercase mb-1">Target Crop</label>
            <select
              value={cropType}
              onChange={(e) => setCropType(e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-xl border input-surface text-sm focus:ring-2 focus:ring-emerald-500 outline-none"
            >
              {["Tomato", "Potato", "Corn (Maize)", "Apple", "Grape", "Bell Pepper", "Peach", "Cherry", "Orange", "Squash", "Strawberry", "Rice", "Chilli", "Cotton", "General"].map((c) => (
                <option key={c} value={c}>
                  {c}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 uppercase mb-1">Voice / Symptom Language</label>
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              className="w-full px-3.5 py-2.5 rounded-xl border input-surface text-sm focus:ring-2 focus:ring-emerald-500 outline-none"
            >
              <option value="en">English (en)</option>
              <option value="kn">Kannada — ಕನ್ನಡ (kn)</option>
              <option value="hi">Hindi — हिन्दी (hi)</option>
            </select>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {/* 1. Image */}
          <div className="p-4 rounded-2xl border border-dashed border-emerald-300 dark:border-emerald-800 bg-emerald-50/40 dark:bg-emerald-950/25">
            <div className="flex items-center gap-2 font-bold text-sm text-emerald-900 dark:text-emerald-300 mb-2">
              <Camera className="w-4 h-4" />
              1. Crop Leaf / Pest Photo (JPG, PNG)
            </div>
            <input
              type="file"
              accept="image/*"
              onChange={(e) => handleImageChange(e.target.files?.[0])}
              className="block w-full text-xs text-slate-600 dark:text-slate-300 file:mr-3 file:py-2 file:px-3 file:rounded-lg file:border-0 file:bg-emerald-700 file:text-white file:font-semibold hover:file:bg-emerald-800"
            />
            {imagePreview && (
              <img src={imagePreview} alt="Crop preview" className="mt-3 h-36 w-full object-cover rounded-xl border border-emerald-200 dark:border-emerald-800" />
            )}
          </div>

          {/* 2. Video */}
          <div className="p-4 rounded-2xl border border-dashed border-emerald-300 dark:border-emerald-800 bg-emerald-50/40 dark:bg-emerald-950/25">
            <div className="flex items-center gap-2 font-bold text-sm text-emerald-900 dark:text-emerald-300 mb-2">
              <Video className="w-4 h-4" />
              2. Field Walk Video (MP4, MOV, AVI)
            </div>
            <input
              type="file"
              accept="video/*"
              onChange={(e) => setVideoFile(e.target.files?.[0] || null)}
              className="block w-full text-xs text-slate-600 dark:text-slate-300 file:mr-3 file:py-2 file:px-3 file:rounded-lg file:border-0 file:bg-emerald-700 file:text-white file:font-semibold hover:file:bg-emerald-800"
            />
            {videoFile && (
              <div className="mt-3 text-xs font-medium text-emerald-800 dark:text-emerald-300 bg-white dark:bg-slate-800 px-3 py-2 rounded-lg border border-emerald-200 dark:border-emerald-800">
                Selected video: {videoFile.name} ({(videoFile.size / (1024 * 1024)).toFixed(2)} MB)
              </div>
            )}
          </div>

          {/* 3. Voice / Whisper */}
          <div className="p-4 rounded-2xl border border-dashed border-emerald-300 dark:border-emerald-800 bg-emerald-50/40 dark:bg-emerald-950/25 space-y-3">
            <div className="flex items-center justify-between">
              <span className="flex items-center gap-2 font-bold text-sm text-emerald-900 dark:text-emerald-300">
                <Mic className="w-4 h-4" />
                3. Voice Input (Whisper STT)
              </span>
              {!recording ? (
                <button
                  type="button"
                  onClick={startRecording}
                  className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-emerald-700 text-white text-xs font-semibold hover:bg-emerald-800"
                >
                  <Mic className="w-3.5 h-3.5" /> Record WAV
                </button>
              ) : (
                <button
                  type="button"
                  onClick={stopRecording}
                  className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-red-600 text-white text-xs font-semibold animate-pulse"
                >
                  <Square className="w-3.5 h-3.5" /> Stop Recording
                </button>
              )}
            </div>

            <input
              type="file"
              accept="audio/*"
              onChange={(e) => setAudioFile(e.target.files?.[0] || null)}
              className="block w-full text-xs text-slate-600 dark:text-slate-300 file:mr-3 file:py-1.5 file:px-3 file:rounded-lg file:border-0 file:bg-emerald-100 dark:file:bg-emerald-900 file:text-emerald-900 dark:file:text-emerald-200 file:font-semibold"
            />
            {audioFile && (
              <div className="text-xs text-emerald-800 dark:text-emerald-300 font-medium">Audio ready: {audioFile.name}</div>
            )}

            <textarea
              rows={2}
              value={transcript}
              onChange={(e) => setTranscript(e.target.value)}
              placeholder="Or type/edit observed symptoms (e.g. 'Brown target spots on lower leaves' / 'ಹಳದಿ ಎಲೆ' / 'सफेद पाउडर')..."
              className="w-full px-3 py-2 rounded-xl border input-surface text-xs focus:ring-2 focus:ring-emerald-500 outline-none"
            />
          </div>

          {/* 4. Soil PDF */}
          <div className="p-4 rounded-2xl border border-dashed border-emerald-300 dark:border-emerald-800 bg-emerald-50/40 dark:bg-emerald-950/25">
            <div className="flex items-center gap-2 font-bold text-sm text-emerald-900 dark:text-emerald-300 mb-2">
              <FileText className="w-4 h-4" />
              4. Soil Test Report (PDF — pH, NPK, OC)
            </div>
            <input
              type="file"
              accept="application/pdf"
              onChange={(e) => setSoilPdf(e.target.files?.[0] || null)}
              className="block w-full text-xs text-slate-600 dark:text-slate-300 file:mr-3 file:py-2 file:px-3 file:rounded-lg file:border-0 file:bg-emerald-700 file:text-white file:font-semibold hover:file:bg-emerald-800"
            />
            {soilPdf && (
              <div className="mt-3 flex items-center gap-2 text-xs font-medium text-emerald-800 dark:text-emerald-300 bg-white dark:bg-slate-800 px-3 py-2 rounded-lg border border-emerald-200 dark:border-emerald-800">
                <Upload className="w-3.5 h-3.5" />
                {soilPdf.name}
              </div>
            )}
          </div>
        </div>

        {error && (
          <div className="p-3.5 rounded-xl bg-red-50 dark:bg-red-950/50 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-300 text-sm">
            {error}
          </div>
        )}

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={loading}
            className="inline-flex items-center gap-2 px-6 py-3 rounded-2xl bg-emerald-700 hover:bg-emerald-800 text-white font-bold text-sm shadow-md transition disabled:opacity-60"
          >
            <Sparkles className="w-4 h-4" />
            {loading ? "Running Multimodal Late-Fusion..." : "Run AI Late-Fusion Diagnosis"}
          </button>
        </div>
      </form>

      {result && (
        <DiagnosisResultView diagnosis={result.diagnosis} modalityOutputs={result.modality_outputs} />
      )}
    </div>
  );
}
