import { Clapperboard, ImagePlus, X } from 'lucide-react'
import { useState } from 'react'
import { useApp } from '../App'
import { api, useFetch, useJob, type Job } from '../api'
import { NeedsSetup } from '../setup'
import { Button, Card, Empty, Field, JobBox, cx, inputCls } from '../ui'
import { ExportButton } from './ImageStudio'

interface Output {
  path: string
  url: string
  kind: string
  name: string
}

// Wan 2.2 5B works best near 832×480; sizes must be multiples of 16/32.
const SHAPES = [
  { label: 'Landscape 832×480', w: 832, h: 480 },
  { label: 'Portrait 480×832', w: 480, h: 832 },
  { label: 'Square 640×640', w: 640, h: 640 },
  { label: 'Small 512×288 (fastest)', w: 512, h: 288 },
  { label: 'HD 1280×704 (slow, 16 GB+)', w: 1280, h: 704 },
]
const LENGTHS = [1, 2, 3, 5]

export default function VideoPage() {
  const { models } = useApp()
  const vidModels = models.filter((m) => m.app === 'video' && m.installed)
  const [model, setModel] = useState('')
  const [prompt, setPrompt] = useState('')
  const [shape, setShape] = useState(0)
  const [seconds, setSeconds] = useState(2)
  const [start, setStart] = useState<{ path: string; url: string; name: string } | null>(null)
  const [jobId, setJobId] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const outputs = useFetch<Output[]>('/api/outputs?limit=120')
  const job = useJob(jobId, () => outputs.reload())
  const busy = job?.status === 'running' || job?.status === 'queued'
  const videos = (outputs.data ?? []).filter((o) => o.kind === 'videos')
  const mid = vidModels.some((m) => m.id === model) ? model : vidModels[0]?.id
  const canStartFromImage = (vidModels.find((m) => m.id === mid)?.io?.in ?? []).includes('image')

  if (!vidModels.length) return <NeedsSetup app="video" what="video generation" />

  const generate = () => {
    setErr(null)
    api
      .post<Job>('/api/video', {
        model_id: mid,
        prompt,
        width: SHAPES[shape].w,
        height: SHAPES[shape].h,
        seconds,
        image: canStartFromImage ? (start?.path ?? null) : null,
      })
      .then((j) => setJobId(j.id))
      .catch((e) => setErr(String(e.message)))
  }

  return (
    <div className="mx-auto max-w-7xl px-8 py-7">
      <h1 className="text-2xl font-semibold">Video Studio</h1>
      <p className="mb-5 text-sm text-muted">Describe a scene, or start from a picture. Clips take a few minutes; you can keep using the app meanwhile.</p>
      <div className="grid gap-6 lg:grid-cols-[380px_1fr]">
        <Card className="space-y-4 self-start p-5">
          {vidModels.length > 1 && (
            <Field label="Model">
              <select className={inputCls} value={mid} onChange={(e) => setModel(e.target.value)}>
                {vidModels.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name}
                  </option>
                ))}
              </select>
            </Field>
          )}
          <Field label="What should happen?">
            <textarea
              className={cx(inputCls, 'h-32')}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="A red fox runs through snowy woods at sunrise, cinematic, slow camera pan"
            />
          </Field>
          {canStartFromImage && (
          <Field label="Start from a picture (optional)" hint="The video begins with this image and animates it.">
            {start ? (
              <div className="relative overflow-hidden rounded-lg border border-line">
                <img src={start.url} alt="" className="max-h-40 w-full object-cover" />
                <button className="absolute right-1.5 top-1.5 rounded-md bg-black/60 p-1" onClick={() => setStart(null)} title="Remove" aria-label="Remove image">
                  <X size={14} />
                </button>
              </div>
            ) : (
              <label className="flex cursor-pointer items-center gap-2 rounded-lg border border-dashed border-line p-3 text-sm text-muted hover:border-accent">
                <ImagePlus size={15} /> Choose an image
                <input
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={async (e) => {
                    const f = e.target.files?.[0]
                    if (!f) return
                    try {
                      const r = await api.upload(f, f.name)
                      setStart({ ...r, name: f.name })
                    } catch (er) {
                      setErr(String((er as Error).message))
                    }
                  }}
                />
              </label>
            )}
          </Field>
          )}
          <div className="grid grid-cols-2 gap-3">
            <Field label="Shape">
              <select className={inputCls} value={shape} onChange={(e) => setShape(Number(e.target.value))}>
                {SHAPES.map((s, i) => (
                  <option key={s.label} value={i}>
                    {s.label}
                  </option>
                ))}
              </select>
            </Field>
            <Field label="Length">
              <select className={inputCls} value={seconds} onChange={(e) => setSeconds(Number(e.target.value))}>
                {LENGTHS.map((s) => (
                  <option key={s} value={s}>
                    {s} second{s > 1 ? 's' : ''}
                  </option>
                ))}
              </select>
            </Field>
          </div>
          <Button className="w-full" disabled={!prompt.trim() || busy} onClick={generate}>
            <Clapperboard size={15} /> Make video
          </Button>
          {err && <p className="text-xs text-bad">{err}</p>}
          <JobBox job={job} onCancel={() => job && api.post(`/api/jobs/${job.id}/cancel`)} />
        </Card>
        <div>
          {job?.status === 'done' && job.result?.url && (
            <Card className="mb-5 overflow-hidden">
              <video src={job.result.url} controls autoPlay loop className="mx-auto max-h-[560px] w-full bg-black" />
              <div className="flex items-center justify-between gap-3 border-t border-line px-4 py-2 text-xs text-muted">
                <span className="truncate">
                  {job.result.seconds}s · {job.result.prompt}
                </span>
                <ExportButton file={job.result.video} />
              </div>
            </Card>
          )}
          <h2 className="mb-3 text-sm font-semibold text-muted">Recent videos</h2>
          {videos.length ? (
            <div className="grid grid-cols-1 gap-3 md:grid-cols-2 xl:grid-cols-3">
              {videos.map((o) => (
                <Card key={o.path} className="overflow-hidden">
                  <video src={o.url} controls loop muted preload="metadata" className="aspect-video w-full bg-black object-contain" />
                  <div className="flex items-center justify-between gap-2 px-3 py-1.5 text-[11px] text-muted">
                    <span className="truncate">{o.name}</span>
                    <ExportButton file={o.path} />
                  </div>
                </Card>
              ))}
            </div>
          ) : (
            <Empty>Your videos will appear here.</Empty>
          )}
        </div>
      </div>
    </div>
  )
}
