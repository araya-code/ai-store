import { Box, Download, Eraser, ImagePlus, Scaling, X } from 'lucide-react'
import { useState, type CSSProperties } from 'react'
import { useApp } from '../App'
import { api, useJob, type Job, type Model } from '../api'
import { NeedsSetup } from '../setup'
import { Button, Card, Field, JobBox, cx, inputCls } from '../ui'
import { ExportButton } from './ImageStudio'

// Shows through the transparent parts of the result.
const CHECKER: CSSProperties = {
  background: 'repeating-conic-gradient(#3a3d46 0% 25%, #2a2d35 0% 50%) 0 0 / 20px 20px',
}

const TOOLS = {
  'remove-bg': {
    label: 'Remove background',
    intro: 'Remove the background from any picture and get a transparent PNG.',
    icon: Eraser,
    action: 'Remove background',
    busy: 'Removing the background…',
    setupTask: 'remove-bg',
    what: 'background removal',
    alt: 'Background removed',
  },
  depth: {
    label: 'Depth map',
    intro: 'Turn any picture into a depth map (white is near) for 3D, parallax, Unity or compositing.',
    icon: Box,
    action: 'Make depth map',
    busy: 'Estimating depth…',
    setupTask: 'depth-map',
    what: 'depth maps',
    alt: 'Depth map preview',
  },
  upscale: {
    label: 'Upscale 4x',
    intro: 'Make small or blurry pictures sharp and four times larger.',
    icon: Scaling,
    action: 'Upscale 4x',
    busy: 'Upscaling…',
    setupTask: 'upscale',
    what: 'upscaling',
    alt: 'Upscaled 4x',
  },
}
type Tool = keyof typeof TOOLS

const toolOf = (m: Model) => (m.run as { tool?: string } | undefined)?.tool ?? 'remove-bg'

const LINK_CLS = 'inline-flex items-center gap-2 rounded-lg border border-line px-3.5 py-2 text-sm font-medium hover:bg-panel-2'

export default function ImageToolsPage({ initialTool }: { initialTool?: string }) {
  const { models } = useApp()
  const [tool, setTool] = useState<Tool>(initialTool === 'depth' || initialTool === 'upscale' ? initialTool : 'remove-bg')
  const [model, setModel] = useState('')
  const [source, setSource] = useState<{ path: string; url: string; name: string } | null>(null)
  // each tool keeps its own job, so switching tools doesn't throw a result away
  const [bgJobId, setBgJobId] = useState<string | null>(null)
  const [depthJobId, setDepthJobId] = useState<string | null>(null)
  const [upscaleJobId, setUpscaleJobId] = useState<string | null>(null)
  // the size of the original, remembered with its URL so a new picture never shows the old size
  const [size, setSize] = useState<{ url: string; text: string } | null>(null)
  const [err, setErr] = useState<string | null>(null)
  const [uploading, setUploading] = useState(false)
  const [starting, setStarting] = useState(false)
  const [over, setOver] = useState(false)
  const bgJob = useJob(bgJobId)
  const depthJob = useJob(depthJobId)
  const upscaleJob = useJob(upscaleJobId)

  const installed = models.filter((m) => m.app === 'image-tool' && m.installed && toolOf(m) === tool)
  const t = TOOLS[tool]
  const jobs = {
    'remove-bg': [bgJobId, bgJob, setBgJobId],
    depth: [depthJobId, depthJob, setDepthJobId],
    upscale: [upscaleJobId, upscaleJob, setUpscaleJobId],
  } as const
  const [jobId, job, setJobId] = jobs[tool]
  const pending = (id: string | null, j: Job | null) => (!!id && !j) || j?.status === 'running' || j?.status === 'queued'
  // `starting` covers the gap before the first poll returns, so one click can't start two jobs
  const busy = starting || pending(jobId, job)
  // the picture is shared by all tools, so it can't change while any of them is working
  const locked = starting || Object.values(jobs).some(([id, j]) => pending(id, j))
  const done = job?.status === 'done' && job.result?.url ? job.result : null
  const mid = installed.some((m) => m.id === model) ? model : installed[0]?.id
  const stem = source?.name.replace(/\.[^.]+$/, '')

  const clearJobs = () => {
    setBgJobId(null)
    setDepthJobId(null)
    setUpscaleJobId(null)
  }

  const pick = async (f?: File) => {
    if (!f || locked || uploading) return
    if (!f.type.startsWith('image/')) {
      setErr('That file is not an image.')
      return
    }
    setErr(null)
    setUploading(true)
    try {
      const r = await api.upload(f, f.name)
      setSource({ ...r, name: f.name })
      clearJobs()
    } catch (e) {
      setErr(String((e as Error).message))
    } finally {
      setUploading(false)
    }
  }

  const run = () => {
    if (!source) return
    setErr(null)
    setStarting(true)
    api
      .post<Job>(`/api/image-tools/${tool}`, { input: source.path, model_id: mid })
      .then((j) => setJobId(j.id))
      .catch((e) => setErr(String(e.message)))
      .finally(() => setStarting(false))
  }

  const fileInput = (
    <input
      type="file"
      accept="image/*"
      className="hidden"
      disabled={locked || uploading}
      onChange={(e) => {
        pick(e.target.files?.[0])
        e.target.value = ''
      }}
    />
  )

  return (
    <div
      className="mx-auto max-w-6xl px-8 py-7"
      onDragOver={(e) => {
        e.preventDefault()
        setOver(true)
      }}
      onDragLeave={(e) => !e.currentTarget.contains(e.relatedTarget as Node) && setOver(false)}
      onDrop={(e) => {
        e.preventDefault()
        setOver(false)
        if (installed.length) pick(e.dataTransfer.files[0])
      }}
    >
      <h1 className="text-2xl font-semibold">Image Tools</h1>
      <p className="mb-4 text-sm text-muted">{t.intro} Everything stays on your PC.</p>

      <div className="mb-5 inline-flex gap-1 rounded-lg border border-line p-1">
        {(Object.keys(TOOLS) as Tool[]).map((k) => (
          <button
            key={k}
            aria-pressed={tool === k}
            disabled={starting}
            className={cx('rounded-md px-3 py-1.5 text-sm', tool === k ? 'bg-panel-2 font-medium' : 'text-muted hover:text-text')}
            onClick={() => {
              setTool(k)
              setErr(null)
            }}
          >
            {TOOLS[k].label}
          </button>
        ))}
      </div>

      {!installed.length ? (
        <NeedsSetup key={tool} app={t.setupTask} what={t.what} />
      ) : (
        <>
          {installed.length > 1 && (
            <div className="mb-4 max-w-xs">
              <Field label="Model">
                <select className={inputCls} value={mid} onChange={(e) => setModel(e.target.value)}>
                  {installed.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.name}
                    </option>
                  ))}
                </select>
              </Field>
            </div>
          )}

          {!source ? (
            <label
              className={cx(
                'flex h-80 cursor-pointer flex-col items-center justify-center gap-3 rounded-2xl border border-dashed text-sm text-muted hover:border-accent',
                over ? 'border-accent bg-accent/5' : 'border-line',
              )}
            >
              <ImagePlus size={32} />
              {uploading ? 'Opening…' : 'Drop an image here, or click to choose one'}
              {fileInput}
            </label>
          ) : (
            <div className="space-y-4">
              <div className="grid gap-4 md:grid-cols-2">
                <Card className={cx('overflow-hidden', over && 'border-accent')}>
                  <div className="flex items-center justify-between border-b border-line px-4 py-2 text-xs text-muted">
                    <span className="truncate">
                      Before{size?.url === source.url && ` · ${size.text}`} · {source.name}
                    </span>
                    <button
                      className="hover:text-text disabled:opacity-40"
                      disabled={locked}
                      title="Remove"
                      aria-label="Remove image"
                      onClick={() => {
                        setSource(null)
                        clearJobs()
                        setErr(null)
                      }}
                    >
                      <X size={14} />
                    </button>
                  </div>
                  <img
                    src={source.url}
                    alt="Original"
                    className="h-96 w-full object-contain"
                    onLoad={(e) => setSize({ url: source.url, text: `${e.currentTarget.naturalWidth}×${e.currentTarget.naturalHeight}` })}
                  />
                </Card>
                <Card className="overflow-hidden">
                  <div className="flex items-center justify-between gap-3 border-b border-line px-4 py-2 text-xs text-muted">
                    <span>After{done && ` · ${done.width}×${done.height}`}</span>
                    {/* for depth, engines want the 16-bit map, not the colored preview */}
                    {done && <ExportButton key={done.depth16 ?? done.image} file={done.depth16 ?? done.image} />}
                  </div>
                  {done ? (
                    <div style={tool === 'depth' ? undefined : CHECKER}>
                      <img src={done.url} alt={t.alt} className="h-96 w-full object-contain" />
                    </div>
                  ) : (
                    <div className="flex h-96 items-center justify-center text-sm text-muted">
                      {busy ? t.busy : 'The result will appear here.'}
                    </div>
                  )}
                </Card>
              </div>

              <div className="flex flex-wrap items-center gap-3">
                <Button disabled={busy || uploading} onClick={run}>
                  <t.icon size={15} /> {t.action}
                </Button>
                {done && tool === 'remove-bg' && (
                  <a href={done.url} download={`${stem}-no-background.png`} className={LINK_CLS}>
                    <Download size={15} /> Download PNG
                  </a>
                )}
                {done && tool === 'upscale' && (
                  <a href={done.url} download={`${stem}-4x.png`} className={LINK_CLS}>
                    <Download size={15} /> Download PNG
                  </a>
                )}
                {done && tool === 'depth' && (
                  <>
                    <a href={done.url} download={`${stem}-depth-preview.png`} className={LINK_CLS}>
                      <Download size={15} /> Preview PNG
                    </a>
                    <a href={done.depth16_url} download={`${stem}-depth-16bit.png`} className={LINK_CLS}>
                      <Download size={15} /> 16-bit PNG
                    </a>
                  </>
                )}
                <label className={cx('inline-flex items-center gap-2 px-2 py-2 text-sm text-muted', locked || uploading ? 'opacity-40' : 'cursor-pointer hover:text-text')}>
                  <ImagePlus size={15} /> {uploading ? 'Opening…' : 'Another image'}
                  {fileInput}
                </label>
              </div>
            </div>
          )}
          {done?.note && <p className="mt-3 text-xs text-muted">{done.note}</p>}
          {err && <p className="mt-3 text-xs text-bad">{err}</p>}
          {job && job.status !== 'done' && (
            <div className="mt-4 max-w-xl">
              <JobBox job={job} onCancel={() => api.post(`/api/jobs/${job.id}/cancel`)} />
            </div>
          )}
        </>
      )}
    </div>
  )
}
