import { Download, Music } from 'lucide-react'
import { useState } from 'react'
import { useApp } from '../App'
import { api, useFetch, useJob, type Job } from '../api'
import { makeMusic, useMusicModels, type MusicResult } from '../musicApi'
import { NeedsSetup } from '../setup'
import { Button, Card, Field, JobBox, inputCls } from '../ui'

export default function MusicStudio() {
  const { models } = useApp()
  const installed = models.filter(m => m.app === 'music' && m.installed).map(m => m.id).join(',')
  const { data, error: loadError } = useMusicModels(installed)
  const [selection, setSelection] = useState('')
  const [prompt, setPrompt] = useState('')
  const [lyrics, setLyrics] = useState('')
  const [seconds, setSeconds] = useState(30)
  const [jobId, setJobId] = useState<string | null>(null)
  const [starting, setStarting] = useState(false)
  const [error, setError] = useState('')
  const history = useFetch<Job[]>('/api/jobs')
  const current = jobId || history.data?.find(j => j.kind === 'music')?.id || null
  const polled = useJob(current, () => history.reload())
  const job = polled?.id === current ? polled : null
  const busy = starting || (!!current && !job) || job?.status === 'queued' || job?.status === 'running'
  const model = data?.find(m => m.id === selection) || data?.[0]
  const recent: MusicResult[] = (history.data || [])
    .filter(j => j.kind === 'music' && j.status === 'done').slice(0, 10).map(j => j.result)

  if (!installed) return <NeedsSetup app="music" what="making music" />
  if (loadError) return <p role="alert">{loadError}</p>
  if (!data) return <p>Loading music models…</p>
  if (!model) return <NeedsSetup app="music" what="making music" />

  async function generate() {
    if (!model || busy || !prompt.trim()) return
    setStarting(true)
    setError('')
    try {
      const next = await makeMusic({ model_id: model.id, prompt: prompt.trim(), lyrics: model.lyrics ? lyrics.trim() : '', seconds })
      setJobId(next.id)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setStarting(false)
    }
  }

  return (
    <div className="mx-auto max-w-5xl space-y-5">
      <h1 className="text-2xl font-semibold">Music Studio</h1>
      <div className="grid gap-5 lg:grid-cols-2">
        <Card className="space-y-4 p-5">
          <Field label="Model">
            <select className={inputCls} value={model.id} onChange={e => setSelection(e.target.value)}>
              {data.map(m => <option key={m.id} value={m.id}>{m.name}</option>)}
            </select>
          </Field>
          <Field label="Describe your music" hint={model.lyrics ? 'Try a genre, mood and instruments.' : 'Use English. Instrumental only. Powered by Stability AI.'}>
            <textarea className={inputCls} rows={3} value={prompt} onChange={e => setPrompt(e.target.value)}
              placeholder="Mellow jazz trio, brushed drums and warm upright bass" />
          </Field>
          {model.lyrics && <Field label="Lyrics (optional)" hint="Leave blank for an instrumental.">
            <textarea className={inputCls} rows={6} value={lyrics} onChange={e => setLyrics(e.target.value)}
              placeholder={'[Verse]\nThe last train hums beneath the stars\n[Chorus]\nTake me home'} />
          </Field>}
          <Field label={`Length · ${seconds} seconds`}>
            <input className="w-full" type="range" min="10" max="120" value={seconds} onChange={e => setSeconds(Number(e.target.value))} />
          </Field>
          <Button onClick={generate} disabled={busy || !prompt.trim()}><Music size={16} /> Generate</Button>
          {error && <p role="alert" className="text-red-400">{error}</p>}
          {job && <JobBox job={job} onCancel={() => api.post(`/api/jobs/${job.id}/cancel`).catch(e => setError(e.message))} />}
        </Card>
        <section className="space-y-3">
          <h2 className="font-semibold">Recent tracks</h2>
          {history.error || (!recent.length && <p className="text-sm opacity-70">Tracks from this session will appear here.</p>)}
          {recent.map(track => (
            <Card key={track.audio} className="space-y-3 p-4">
              <p className="break-words">{track.prompt}</p>
              {track.note && <p>{track.note}</p>}
              <audio className="w-full" controls preload="none" src={track.url} />
              <a className="inline-flex items-center gap-2 text-sm" href={track.url} download>
                <Download size={15} /> Download WAV · {track.seconds}s
              </a>
            </Card>
          ))}
        </section>
      </div>
    </div>
  )
}
