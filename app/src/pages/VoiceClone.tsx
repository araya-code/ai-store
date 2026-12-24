import { FileAudio, Mic, ShieldCheck, Square, Volume2 } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { useApp } from '../App'
import { api, useJob, type Job } from '../api'
import { NeedsSetup } from '../setup'
import { Button, Card, Field, JobBox, cx, inputCls } from '../ui'
import { ExportButton } from './ImageStudio'

const MAX_RECORD_SECONDS = 15

export default function VoiceClonePanel() {
  const { models } = useApp()
  const cloneModels = models.filter((m) => m.app === 'voice-clone' && m.installed)
  const [model, setModel] = useState('')
  const [ref, setRef] = useState<{ path: string; url: string; name: string } | null>(null)
  const [uploading, setUploading] = useState(false)
  const [text, setText] = useState('Hello! This is my own voice, generated completely offline on my computer.')
  const [speed, setSpeed] = useState(1)
  const [consent, setConsent] = useState(false)
  const [jobId, setJobId] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const [recording, setRecording] = useState(false)
  const recorder = useRef<MediaRecorder | null>(null)
  const job = useJob(jobId)
  const [starting, setStarting] = useState(false)
  const mid = model || cloneModels[0]?.id

  // Leaving the page must release the microphone.
  useEffect(
    () => () => {
      const r = recorder.current
      if (!r) return
      r.onstop = null
      r.stream.getTracks().forEach((t) => t.stop())
    },
    [],
  )

  if (!cloneModels.length) return <NeedsSetup app="voice-clone" what="voice cloning" />

  const upload = async (f: File | Blob, name: string) => {
    setErr(null)
    setUploading(true)
    try {
      const r = await api.upload(f, name)
      setRef({ ...r, name: f instanceof File ? f.name : 'Microphone recording' })
      setConsent(false) // consent is for one voice, so ask again for a new clip
    } catch (e) {
      setErr(String((e as Error).message))
    } finally {
      setUploading(false)
    }
  }

  const record = async () => {
    setErr(null)
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      const r = new MediaRecorder(stream)
      const chunks: Blob[] = []
      const timer = setTimeout(() => r.state !== 'inactive' && r.stop(), MAX_RECORD_SECONDS * 1000)
      r.ondataavailable = (e) => chunks.push(e.data)
      r.onstop = () => {
        clearTimeout(timer)
        stream.getTracks().forEach((t) => t.stop())
        recorder.current = null
        setRecording(false)
        upload(new Blob(chunks, { type: r.mimeType }), 'recording.webm')
      }
      recorder.current = r
      r.start()
      setRecording(true)
    } catch (e) {
      setErr(`Could not use the microphone: ${(e as Error).message}`)
    }
  }

  // Busy from the click until the job ends (also before its first poll), so one click = one job.
  const running = starting || (!!jobId && (!job || job.id !== jobId || job.status === 'running' || job.status === 'queued'))
  const generate = () => {
    if (running) return
    setErr(null)
    setStarting(true)
    api
      .post<Job>('/api/voice-clone', { model_id: mid, text, ref_audio: ref!.path, consent, speed })
      .then((j) => setJobId(j.id))
      .catch((e) => setErr(String(e.message)))
      .finally(() => setStarting(false))
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[1fr_340px]">
      <Card className="space-y-4 p-5">
        <Field label="Text to speak" hint="This model speaks English.">
          <textarea className={cx(inputCls, 'h-48')} value={text} onChange={(e) => setText(e.target.value)} />
        </Field>
        <label className="flex items-start gap-2 rounded-lg border border-line bg-panel-2 p-3 text-sm">
          <input type="checkbox" className="mt-0.5" checked={consent} onChange={(e) => setConsent(e.target.checked)} />
          <span>
            <span className="flex items-center gap-1.5 font-medium">
              <ShieldCheck size={14} className="text-good" /> This is my own voice, or I have the speaker's permission to clone it.
            </span>
            <span className="mt-1 block text-xs text-muted">Never use it to impersonate someone. Tell listeners the audio is AI-generated.</span>
          </span>
        </label>
        <div className="flex items-center gap-3">
          <Button disabled={!ref || !consent || !text.trim() || uploading || recording || running} onClick={generate}>
            <Volume2 size={15} /> Generate
          </Button>
          <span className="text-xs text-muted">{ref ? `${text.length} characters` : 'Add a reference clip first'}</span>
        </div>
        {err && <p className="text-xs text-bad">{err}</p>}
        <JobBox job={job} onCancel={() => job && api.post(`/api/jobs/${job.id}/cancel`)} />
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
        <div className="space-y-2">
          <span className="block text-xs font-medium text-muted">Voice to clone</span>
          <label className="flex cursor-pointer items-center justify-center gap-2 rounded-lg border border-dashed border-line p-4 text-sm text-muted hover:border-accent hover:text-text">
            <FileAudio size={16} className="shrink-0" />
            <span className="truncate">{uploading ? 'Adding clip…' : (ref?.name ?? 'Choose a voice clip')}</span>
            <input
              type="file"
              accept="audio/*,video/*"
              className="hidden"
              disabled={uploading || recording}
              onChange={(e) => {
                const f = e.target.files?.[0]
                e.target.value = '' // lets the same file be picked again
                if (f) upload(f, f.name)
              }}
            />
          </label>
          <Button variant="outline" className="w-full" disabled={uploading} onClick={() => (recording ? recorder.current?.stop() : record())}>
            {recording ? <Square size={14} className="text-bad" /> : <Mic size={14} />} {recording ? 'Stop recording' : 'Record from microphone'}
          </Button>
          {ref && <audio controls src={ref.url} className="w-full" />}
          <p className="text-[11px] text-muted">Use 5 to 15 seconds of one person speaking clearly, without music or noise.</p>
        </div>
        {cloneModels.length > 1 && (
          <Field label="Model">
            <select className={inputCls} value={mid} onChange={(e) => setModel(e.target.value)}>
              {cloneModels.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}
                </option>
              ))}
            </select>
          </Field>
        )}
        <Field label={`Speed ${speed.toFixed(2)}×`}>
          <input type="range" min={0.6} max={1.6} step={0.05} value={speed} onChange={(e) => setSpeed(Number(e.target.value))} className="w-full" />
        </Field>
      </Card>
    </div>
  )
}
