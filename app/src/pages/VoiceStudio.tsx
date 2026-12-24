import { AudioLines, FileAudio, Mic, Square, Volume2 } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { useApp } from '../App'
import { api, useJob, type Job, type Voice } from '../api'
import { Badge, Button, Card, Field, JobBox, cx, inputCls } from '../ui'
import { NeedsSetup } from '../setup'
import { ExportButton } from './ImageStudio'
import DubPanel from './DubPanel'
import VoiceClonePanel from './VoiceClone'

type Tab = 'transcribe' | 'speak' | 'clone' | 'dub'

export default function VoicePage({ initialTab }: { initialTab?: string }) {
  const [tab, setTab] = useState<Tab>((['transcribe', 'speak', 'clone', 'dub'].includes(initialTab ?? '') ? initialTab : 'transcribe') as Tab)
  const tabs: { id: Tab; label: string }[] = [
    { id: 'transcribe', label: 'Speech → text' },
    { id: 'speak', label: 'Text → speech' },
    { id: 'dub', label: 'Translate & dub' },
    { id: 'clone', label: 'Voice cloning' },
  ]
  return (
    <div className="mx-auto max-w-6xl px-8 py-7">
      <div className="mb-1 flex items-center gap-2 text-xs text-muted">
        <AudioLines size={14} /> Everything runs offline on your CPU or GPU
      </div>
      <h1 className="mb-5 text-2xl font-semibold">Voice Studio</h1>
      <div className="mb-6 flex gap-1 rounded-xl border border-line bg-panel p-1">
        {tabs.map((t) => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={cx('flex-1 rounded-lg px-3 py-2 text-sm transition', tab === t.id ? 'bg-accent/20 text-text' : 'text-muted hover:text-text')}
          >
            {t.label}
          </button>
        ))}
      </div>
      {tab === 'transcribe' && <Transcribe />}
      {tab === 'speak' && <Speak />}
      {tab === 'dub' && <DubPanel />}
      {tab === 'clone' && <VoiceClonePanel />}
    </div>
  )
}

function useRecorder() {
  const [rec, setRec] = useState<MediaRecorder | null>(null)
  const chunks = useRef<Blob[]>([])
  const start = async (onStop: (b: Blob) => void) => {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    const r = new MediaRecorder(stream)
    chunks.current = []
    r.ondataavailable = (e) => chunks.current.push(e.data)
    r.onstop = () => {
      stream.getTracks().forEach((t) => t.stop())
      onStop(new Blob(chunks.current, { type: r.mimeType }))
      setRec(null)
    }
    r.start()
    setRec(r)
  }
  return { recording: !!rec, start, stop: () => rec?.stop() }
}

function Transcribe() {
  const { models } = useApp()
  const sttModels = models.filter((m) => m.app === 'transcribe' && m.installed)
  const [model, setModel] = useState('')
  const [file, setFile] = useState<{ path: string; name: string } | null>(null)
  const [language, setLanguage] = useState('')
  const [toEnglish, setToEnglish] = useState(false)
  const [jobId, setJobId] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const job = useJob(jobId)
  const recorder = useRecorder()
  const mid = model || sttModels[0]?.id

  if (!sttModels.length)
    return (
      <NeedsSetup app="transcribe" what="speech to text" />
    )

  const upload = async (f: File | Blob, name?: string) => {
    setErr(null)
    const r = await api.upload(f, name)
    setFile({ path: r.path, name: f instanceof File ? f.name : 'Microphone recording' })
  }
  const run = () =>
    api
      .post<Job>('/api/transcribe', { model_id: mid, input: file!.path, language, task: toEnglish ? 'translate' : 'transcribe' })
      .then((j) => setJobId(j.id))
      .catch((e) => setErr(String(e.message)))
  const res = job?.status === 'done' ? job.result : null

  return (
    <div className="grid gap-6 lg:grid-cols-[360px_1fr]">
      <Card className="space-y-4 self-start p-5">
        <Field label="Model">
          <select className={inputCls} value={mid} onChange={(e) => setModel(e.target.value)}>
            {sttModels.map((m) => (
              <option key={m.id} value={m.id}>
                {m.name}
              </option>
            ))}
          </select>
        </Field>
        <div className="space-y-2">
          <label className="flex cursor-pointer items-center justify-center gap-2 rounded-lg border border-dashed border-line p-4 text-sm text-muted hover:border-accent hover:text-text">
            <FileAudio size={16} /> {file ? file.name : 'Choose audio or video file'}
            <input type="file" accept="audio/*,video/*" className="hidden" onChange={(e) => e.target.files?.[0] && upload(e.target.files[0])} />
          </label>
          <Button
            variant="outline"
            className="w-full"
            onClick={() => (recorder.recording ? recorder.stop() : recorder.start((b) => upload(b, 'recording.webm')))}
          >
            {recorder.recording ? <Square size={14} className="text-bad" /> : <Mic size={14} />} {recorder.recording ? 'Stop recording' : 'Record from microphone'}
          </Button>
        </div>
        <Field label="Language" hint="Leave empty to detect automatically (Whisper)">
          <input className={inputCls} placeholder="e.g. hi, en, es" value={language} onChange={(e) => setLanguage(e.target.value)} />
        </Field>
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" checked={toEnglish} onChange={(e) => setToEnglish(e.target.checked)} /> Translate speech to English (Whisper)
        </label>
        <Button className="w-full" disabled={!file || job?.status === 'running'} onClick={run}>
          Transcribe
        </Button>
        {err && <p className="text-xs text-bad">{err}</p>}
        <JobBox job={job} onCancel={() => job && api.post(`/api/jobs/${job.id}/cancel`)} />
      </Card>
      <Card className="min-h-72 p-5">
        {res ? (
          <>
            <div className="mb-3 flex flex-wrap items-center gap-2 text-xs text-muted">
              <Badge>{res.language}</Badge> {res.duration}s · {res.segments} segments
              <a className="ml-auto text-accent" href={res.srt_url} download>
                Download .srt
              </a>
              <a className="text-accent" href={res.txt_url} download>
                .txt
              </a>
              <ExportButton file={res.srt} />
            </div>
            <p className="whitespace-pre-wrap text-sm leading-relaxed">{res.text}</p>
          </>
        ) : (
          <p className="text-sm text-muted">The transcript appears here, with subtitles (.srt) you can load in any video player or editor.</p>
        )}
      </Card>
    </div>
  )
}

function Speak() {
  const { models } = useApp()
  const ttsModels = models.filter((m) => m.app === 'speak' && m.installed)
  const [model, setModel] = useState('')
  const mid = model || ttsModels[0]?.id
  const voices: Voice[] = useMemo(() => models.find((m) => m.id === mid)?.run?.voices ?? [], [models, mid])
  const [voice, setVoice] = useState('af_heart')
  const [speed, setSpeed] = useState(1)
  const [text, setText] = useState('Hello! This voice was generated completely offline on my own computer.')
  const [jobId, setJobId] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const job = useJob(jobId)
  const groups = useMemo(() => {
    const g: Record<string, Voice[]> = {}
    for (const v of voices) (g[v.language] ??= []).push(v)
    return g
  }, [voices])

  if (!ttsModels.length)
    return (
      <NeedsSetup app="speak" what="text to voice" />
    )

  return (
    <div className="grid gap-6 lg:grid-cols-[1fr_320px]">
      <Card className="space-y-4 p-5">
        <Field label="Text">
          <textarea className={cx(inputCls, 'h-56')} value={text} onChange={(e) => setText(e.target.value)} />
        </Field>
        <div className="flex items-center gap-3">
          <Button
            disabled={!text.trim() || job?.status === 'running'}
            onClick={() =>
              api
                .post<Job>('/api/speak', { model_id: mid, text, voice, speed })
                .then((j) => setJobId(j.id))
                .catch((e) => setErr(String(e.message)))
            }
          >
            <Volume2 size={15} /> Speak
          </Button>
          <span className="text-xs text-muted">{text.length} characters</span>
        </div>
        {err && <p className="text-xs text-bad">{err}</p>}
        <JobBox job={job} />
        {job?.status === 'done' && (
          <div className="space-y-2">
            <audio controls autoPlay src={job.result.url} className="w-full" />
            <div className="flex items-center gap-3 text-xs text-muted">
              {job.result.duration}s of audio in {job.result.seconds}s
              <a className="text-accent" href={job.result.url} download>
                Download .wav
              </a>
              <ExportButton file={job.result.audio} />
            </div>
          </div>
        )}
      </Card>
      <Card className="space-y-4 self-start p-5">
        <Field label="Model">
          <select className={inputCls} value={mid} onChange={(e) => setModel(e.target.value)}>
            {ttsModels.map((m) => (
              <option key={m.id} value={m.id}>
                {m.name}
              </option>
            ))}
          </select>
        </Field>
        <Field label="Voice">
          <select className={inputCls} value={voice} onChange={(e) => setVoice(e.target.value)}>
            {Object.entries(groups).map(([lang, vs]) => (
              <optgroup key={lang} label={lang}>
                {vs.map((v) => (
                  <option key={v.name} value={v.name}>
                    {v.label} ({v.gender})
                  </option>
                ))}
              </optgroup>
            ))}
          </select>
        </Field>
        <Field label={`Speed ${speed.toFixed(2)}×`}>
          <input type="range" min={0.6} max={1.6} step={0.05} value={speed} onChange={(e) => setSpeed(Number(e.target.value))} className="w-full" />
        </Field>
        <p className="text-[11px] text-muted">Pick a voice that matches the language of your text.</p>
      </Card>
    </div>
  )
}

