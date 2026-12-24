import { Send, Sparkles } from 'lucide-react'
import { useState } from 'react'
import { useApp } from '../App'
import { api, useFetch, useJob, type Job } from '../api'
import { Button, Card, Empty, Field, JobBox, cx, inputCls } from '../ui'
import { NeedsSetup } from '../setup'

interface Output {
  path: string
  url: string
  kind: string
  name: string
}

const SIZES = [
  { label: "Model's best size", w: 0, h: 0 },
  { label: 'Square 1024', w: 1024, h: 1024 },
  { label: 'Portrait 768×1024', w: 768, h: 1024 },
  { label: 'Landscape 1024×768', w: 1024, h: 768 },
  { label: 'Wide 1280×720', w: 1280, h: 720 },
  { label: 'Small 512 (fast)', w: 512, h: 512 },
]

export function ExportButton({ file }: { file: string }) {
  const { settings, go } = useApp()
  const [msg, setMsg] = useState<string | null>(null)
  const targets = settings?.export_targets ?? []
  if (!targets.length)
    return (
      <button className="text-xs text-muted hover:text-text" onClick={() => go({ page: 'settings' })}>
        Set up Unity / Godot export
      </button>
    )
  return (
    <span className="inline-flex items-center gap-2">
      {targets.map((t) => (
        <button
          key={t.name}
          className="inline-flex items-center gap-1 text-xs text-muted hover:text-text"
          onClick={() =>
            api
              .post<{ path: string }>('/api/export', { file, target: t.name })
              .then((r) => setMsg(`Sent to ${r.path}`))
              .catch((e) => setMsg(String(e.message)))
          }
        >
          <Send size={12} /> {t.name}
        </button>
      ))}
      {msg && <span className="text-[11px] text-good">{msg}</span>}
    </span>
  )
}

export default function ImagePage() {
  const { models } = useApp()
  const imgModels = models.filter((m) => m.app === 'image' && m.installed)
  const [model, setModel] = useState('')
  const [prompt, setPrompt] = useState('')
  const [size, setSize] = useState(0)
  const [steps, setSteps] = useState<number | ''>('')
  const [seed, setSeed] = useState<number | ''>('')
  const [jobId, setJobId] = useState<string | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const outputs = useFetch<Output[]>('/api/outputs?limit=80')
  const job = useJob(jobId, () => outputs.reload())
  const busy = job?.status === 'running' || job?.status === 'queued'
  const images = (outputs.data ?? []).filter((o) => o.kind === 'images')
  const mid = model || imgModels[0]?.id

  if (!imgModels.length)
    return (
      <NeedsSetup app="image" what="image generation" />
    )

  const generate = () => {
    setErr(null)
    api
      .post<Job>('/api/image', {
        model_id: mid,
        prompt,
        width: SIZES[size].w || null,
        height: SIZES[size].h || null,
        steps: steps || null,
        seed: seed === '' ? -1 : seed,
      })
      .then((j) => setJobId(j.id))
      .catch((e) => setErr(String(e.message)))
  }

  return (
    <div className="mx-auto max-w-7xl px-8 py-7">
      <h1 className="mb-5 text-2xl font-semibold">Image Studio</h1>
      <div className="grid gap-6 lg:grid-cols-[380px_1fr]">
        <Card className="space-y-4 self-start p-5">
          <Field label="Model">
            <select className={inputCls} value={mid} onChange={(e) => setModel(e.target.value)}>
              {imgModels.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Describe the image">
            <textarea
              className={cx(inputCls, 'h-36')}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="A cozy pixel-art bakery at dawn, warm light, game background"
            />
          </Field>
          <Field label="Size">
            <select className={inputCls} value={size} onChange={(e) => setSize(Number(e.target.value))}>
              {SIZES.map((s, i) => (
                <option key={s.label} value={i}>
                  {s.label}
                </option>
              ))}
            </select>
          </Field>
          <div className="grid grid-cols-2 gap-3">
            <Field label="Steps" hint="Blank = model default">
              <input className={inputCls} type="number" min={1} max={60} value={steps} onChange={(e) => setSteps(e.target.value ? Number(e.target.value) : '')} />
            </Field>
            <Field label="Seed" hint="Blank = random">
              <input className={inputCls} type="number" value={seed} onChange={(e) => setSeed(e.target.value ? Number(e.target.value) : '')} />
            </Field>
          </div>
          <Button className="w-full" disabled={!prompt.trim() || busy} onClick={generate}>
            <Sparkles size={15} /> Generate
          </Button>
          {err && <p className="text-xs text-bad">{err}</p>}
          <JobBox job={job} onCancel={() => job && api.post(`/api/jobs/${job.id}/cancel`)} />
        </Card>
        <div>
          {job?.status === 'done' && job.result?.url && (
            <Card className="mb-5 overflow-hidden">
              <img src={job.result.url} alt={job.result.prompt} className="mx-auto max-h-[560px] object-contain" />
              <div className="flex items-center justify-between gap-3 border-t border-line px-4 py-2 text-xs text-muted">
                <span className="truncate">{job.result.prompt}</span>
                <ExportButton file={job.result.image} />
              </div>
            </Card>
          )}
          <h2 className="mb-3 text-sm font-semibold text-muted">Recent images</h2>
          {images.length ? (
            <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-4">
              {images.map((o) => (
                <a key={o.path} href={o.url} target="_blank" rel="noreferrer" className="group overflow-hidden rounded-lg border border-line">
                  <img src={o.url} alt="" loading="lazy" className="aspect-square w-full object-cover transition group-hover:scale-105" />
                </a>
              ))}
            </div>
          ) : (
            <Empty>Your images will appear here.</Empty>
          )}
        </div>
      </div>
    </div>
  )
}
