import { Download, ImagePlus, RotateCcw, Sparkles } from 'lucide-react'
import { useState } from 'react'
import { useApp } from '../App'
import { api, useJob, type Job } from '../api'
import { NeedsSetup } from '../setup'
import { Button, Card, Field, JobBox, inputCls } from '../ui'

const EXAMPLES = [
  'Make it look like a watercolor painting',
  'Change the season to winter',
  'Remove the background people',
]

export default function ImageEditPanel() {
  const { models } = useApp()
  const editors = models.filter((m) => m.app === 'image-edit' && m.installed)
  const [model, setModel] = useState('')
  const [source, setSource] = useState<{ path: string; url: string; name: string } | null>(null)
  const [instruction, setInstruction] = useState('')
  const [jobId, setJobId] = useState<string | null>(null)
  const [uploading, setUploading] = useState(false)
  const [starting, setStarting] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const polledJob = useJob(jobId)
  const job = jobId && polledJob?.id === jobId ? polledJob : null
  const busy = starting || (!!jobId && !job) || job?.status === 'queued' || job?.status === 'running'
  const result = !starting && job?.status === 'done' ? job.result : null
  const modelId = editors.some((m) => m.id === model) ? model : editors[0]?.id

  if (!editors.length) return <NeedsSetup app="image-edit" what="image editing" />

  const upload = async (file?: File) => {
    if (!file || busy || uploading) return
    setError(null)
    setUploading(true)
    try {
      const uploaded = await api.upload(file)
      setSource({ ...uploaded, name: file.name })
      setJobId(null)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setUploading(false)
    }
  }

  const edit = async () => {
    if (!source || !instruction.trim() || busy || uploading) return
    setError(null)
    setStarting(true)
    try {
      const next = await api.post<Job>('/api/image-edit', {
        input: source.path,
        instruction: instruction.trim(),
        model_id: modelId,
      })
      setJobId(next.id)
    } catch (e) {
      setError((e as Error).message)
    } finally {
      setStarting(false)
    }
  }

  const editAgain = () => {
    if (!result) return
    setSource({ path: result.image, url: result.url, name: 'Edited image' })
    setInstruction('')
    setJobId(null)
    setError(null)
  }

  return (
    <div className="mx-auto max-w-6xl space-y-4 px-8 py-7">
      <h1 className="text-2xl font-semibold">Edit an image</h1>
      <Card className="space-y-4 p-4">
        <label className="flex w-fit cursor-pointer flex-wrap items-center gap-2 text-sm text-muted">
          <ImagePlus size={16} />
          {uploading ? 'Uploading…' : source ? 'Choose another PNG or JPEG' : 'Choose a PNG or JPEG'}
          <input
            type="file"
            accept="image/png,image/jpeg,.png,.jpg,.jpeg"
            className="sr-only"
            disabled={busy || uploading}
            onChange={(e) => {
              void upload(e.target.files?.[0])
              e.target.value = ''
            }}
          />
        </label>
        {editors.length > 1 && (
          <Field label="Model">
            <select className={inputCls} value={modelId} disabled={busy} onChange={(e) => setModel(e.target.value)}>
              {editors.map((m) => <option key={m.id} value={m.id}>{m.name}</option>)}
            </select>
          </Field>
        )}
        <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); void edit() }}>
          <Field label="Editing instruction">
            <textarea
              className={inputCls}
              rows={3}
              value={instruction}
              placeholder="Make it night time"
              disabled={busy}
              onChange={(e) => setInstruction(e.target.value)}
            />
          </Field>
          <div className="flex flex-wrap gap-2">
            {EXAMPLES.map((example) => (
              <button
                type="button"
                key={example}
                disabled={busy}
                onClick={() => setInstruction(example)}
                className="rounded-full border border-line px-3 py-1 text-xs text-muted hover:bg-panel-2 disabled:opacity-40"
              >
                {example}
              </button>
            ))}
          </div>
          <Button type="submit" disabled={!source || !instruction.trim() || busy || uploading}>
            <Sparkles size={15} /> {starting ? 'Starting…' : 'Edit'}
          </Button>
        </form>
      </Card>

      {error && <p role="alert" className="text-sm text-bad">{error}</p>}
      {job && job.status !== 'done' && (
        <JobBox job={job} onCancel={() => {
          api.post(`/api/jobs/${job.id}/cancel`).catch((e) => setError(e.message))
        }} />
      )}

      {source && (
        <div className="grid gap-4 md:grid-cols-2">
          <Card className="overflow-hidden">
            <div className="truncate border-b border-line px-4 py-2 text-sm">Before · {source.name}</div>
            <img src={source.url} alt="Input image" className="h-80 w-full object-contain" />
          </Card>
          {result && (
            <Card className="overflow-hidden">
              <div className="border-b border-line px-4 py-2 text-sm">After</div>
              <img src={result.url} alt="Edited image" className="h-80 w-full object-contain" />
              <div className="flex flex-wrap items-center gap-3 border-t border-line px-4 py-2">
                <a
                  href={result.url}
                  download="edited-image.png"
                  className="inline-flex items-center gap-2 rounded-lg border border-line px-3.5 py-2 text-sm hover:bg-panel-2"
                >
                  <Download size={15} /> Download PNG
                </a>
                <Button variant="outline" disabled={uploading} onClick={editAgain}>
                  <RotateCcw size={15} /> Edit again
                </Button>
              </div>
            </Card>
          )}
        </div>
      )}
    </div>
  )
}
