import { Download, FileAudio, Languages } from 'lucide-react'
import { useState } from 'react'
import { useApp } from '../App'
import { api, useFetch, useJob, type Job, type Voice } from '../api'
import { NeedsSetup } from '../setup'
import { Button, Card, Field, JobBox, inputCls } from '../ui'

type Language = { lang: string; language: string; voices: Voice[] }

export default function DubPanel() {
  const { models } = useApp()
  const installed = models.filter((m) => m.installed)
  const kokoro = installed.find((m) => m.app === 'speak' && m.id.startsWith('kokoro'))
  const languages = useFetch<Language[]>(kokoro ? '/api/dub/languages' : null, [kokoro?.id])
  const [file, setFile] = useState<File | null>(null)
  const [lang, setLang] = useState('')
  const [voice, setVoice] = useState('')
  const [volume, setVolume] = useState(15)
  const [starting, setStarting] = useState(false)
  const [error, setError] = useState('')
  const [jobId, setJobId] = useState<string | null>(null)
  const job = useJob(jobId)
  const busy = starting || (!!jobId && (!job || job.status === 'running' || job.status === 'queued'))
  const result = job?.status === 'done' ? job.result : null
  const target = languages.data?.find((l) => l.lang === lang) ?? languages.data?.[0]

  if (!installed.some((m) => m.app === 'transcribe'))
    return <NeedsSetup app="transcribe" what="speech recognition" />
  if (!installed.some((m) => m.app === 'chat' && m.runtime === 'llamacpp'))
    return <NeedsSetup app="chat" what="a chat model for translation" />
  if (!kokoro) return <NeedsSetup app="speak" what="Kokoro text to speech" />

  function selectFile(next?: File) {
    if (!next || busy) return
    setFile(next)
    setJobId(null)
    setError('')
  }

  async function run() {
    if (!file || !target || busy) return
    setStarting(true)
    setError('')
    setJobId(null)
    try {
      const { path } = await api.upload(file)
      const j = await api.post<Job>('/api/dub', {
        input: path, target_lang: target.lang, voice: voice || null, keep_original_volume: volume / 100,
      })
      setJobId(j.id)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setStarting(false)
    }
  }

  return (
    <div className="grid gap-6 lg:grid-cols-[360px_1fr]">
      <Card className="space-y-4 self-start p-5">
        <label
          className="flex cursor-pointer flex-col items-center gap-2 rounded-xl border border-dashed border-line px-4 py-6 text-center text-sm hover:border-accent focus-within:border-accent"
          onDragOver={(e) => e.preventDefault()}
          onDrop={(e) => { e.preventDefault(); selectFile(e.dataTransfer.files[0]) }}
        >
          <FileAudio className="text-accent" />
          <span className="max-w-full truncate">{file?.name ?? 'Drop audio or video here'}</span>
          <span className="text-xs text-muted">{file ? 'Choose another file' : 'or click to browse'}</span>
          <input type="file" className="sr-only" accept="audio/*,video/*,.mkv,.m4a" disabled={busy}
            onChange={(e) => selectFile(e.target.files?.[0])} />
        </label>
        <Field label="Target language">
          <select className={inputCls} disabled={busy || !target} value={target?.lang ?? ''}
            onChange={(e) => { setLang(e.target.value); setVoice('') }}>
            {languages.data?.map((l) => <option key={l.lang} value={l.lang}>{l.language}</option>)}
          </select>
        </Field>
        <Field label="Voice">
          <select className={inputCls} disabled={busy} value={voice} onChange={(e) => setVoice(e.target.value)}>
            <option value="">Automatic</option>
            {target?.voices.map((v) => <option key={v.id} value={v.name}>{v.label || v.name} · {v.gender}</option>)}
          </select>
        </Field>
        <Field label={`Original audio · ${volume}%`} hint="Set to 0% to mute the entire original track.">
          <input type="range" className="w-full accent-accent" min={0} max={100} disabled={busy}
            value={volume} onChange={(e) => setVolume(Number(e.target.value))} />
        </Field>
        <Button className="w-full" disabled={busy || !file || !target} onClick={run}>
          <Languages size={16} /> {starting ? 'Uploading…' : busy ? 'Dubbing…' : 'Dub'}
        </Button>
        {languages.error && <button className="text-sm text-bad" onClick={languages.reload}>{languages.error} · Retry</button>}
        {error && <p role="alert" className="text-sm text-bad">{error}</p>}
      </Card>
      <Card className="min-w-0 space-y-4 self-start p-5">
        <h2 className="font-semibold">Dubbed media & subtitles</h2>
        {!job && <p className="text-sm text-muted">A speech recognition model transcribes the dialogue, a local language model translates it, and Kokoro speaks each line in time with the original.</p>}
        <JobBox job={job} onCancel={() => api.post(`/api/jobs/${jobId}/cancel`).catch((e) => setError(e.message))} />
        {result && (
          <>
            {result.output.endsWith('.mp4')
              ? <video controls className="max-h-[440px] w-full rounded-xl bg-black" src={result.url} />
              : <audio controls className="w-full" src={result.url} />}
            <div className="flex flex-wrap gap-5 text-sm text-accent">
              <a className="flex items-center gap-2" href={result.url} download><Download size={15} /> Download {result.output.endsWith('.mp4') ? 'MP4' : 'WAV'}</a>
              <a className="flex items-center gap-2" href={result.srt_url} download><Download size={15} /> Subtitles (.srt)</a>
            </div>
          </>
        )}
      </Card>
    </div>
  )
}
