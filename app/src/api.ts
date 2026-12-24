// Typed client for the local AI Store engine (127.0.0.1 only).
import { useEffect, useRef, useState } from 'react'

export type Tier = 'eco' | 'balanced' | 'high' | 'max'
export type Level = 'great' | 'ok' | 'slow' | 'no'

export interface Hardware {
  os: string
  cpu: string
  cpu_cores: number
  ram_gb: number
  ram_free_gb: number
  gpu: string | null
  vram_gb: number
  backend: string
  tier: Tier
  tier_label: string
  tiers: { id: Tier; label: string; rule: string }[]
  disk_free_gb: number
  detected_by: string
}

export interface Verdict {
  level: Level
  text: string
}

export interface Variant {
  id: string
  label: string
  tier: Tier
  vram_gb: number
  ram_gb: number
  disk_gb?: number
  verdict: Verdict
}

export interface Voice {
  id: number
  name: string
  lang: string
  language: string
  gender: string
  label: string
}

export interface Model {
  id: string
  name: string
  publisher: string
  category: string
  app: string
  runtime: string
  available: boolean
  needs_newer_app?: boolean
  summary: string
  description: string
  tags: string[]
  license: { id: string; commercial: 'yes' | 'no' | 'conditional' | 'unknown'; note?: string }
  homepage: string
  status: 'V' | 'P' | 'U'
  gated: boolean
  quality: number
  variants: Variant[]
  recommended_variant: string | null
  verdict: Verdict
  installed: null | { variant: string; bytes: number; installed_at: number; backend: string }
  rating: { count: number; avg: number | null }
  stats?: { likes: number; downloads: number; updated: string }
  media?: { images: string[]; video?: string; demos?: Demo[] }
  io?: { in: string[]; out: string[] }
  run?: { voices?: Voice[]; default_voice?: number }
}

export interface Job {
  id: string
  kind: string
  title: string
  status: 'queued' | 'running' | 'done' | 'error' | 'cancelled'
  progress: number
  message: string
  result: any
  error: string | null
  meta: any
  logs?: string[]
}

export interface PipelineInput {
  id: string
  type: 'text' | 'audio' | 'image' | 'file'
  label: string
  default?: string
}

export interface Pipeline {
  id: string
  name: string
  description?: string
  category?: string
  tier?: Tier
  inputs: PipelineInput[]
  steps: { id: string; uses: string; label?: string; with: Record<string, string> }[]
  check: { ready: boolean; error?: string; steps: { step: string; app: string; model: string | null; ready: boolean; suggestions: string[] }[] }
  planned_by?: string
}

export interface Settings {
  hf_token_set: boolean
  accepted_disclaimer: boolean
  export_targets: { name: string; kind: 'unity' | 'godot' | 'blender' | 'folder'; path: string }[]
  runtime_backend: string
  engine_dir: string
  mcp_command?: string[]
  data_dir: string
}

async function req<T>(method: string, path: string, body?: unknown): Promise<T> {
  const r = await fetch(path, {
    method,
    headers: body instanceof FormData || body === undefined ? undefined : { 'Content-Type': 'application/json' },
    body: body instanceof FormData ? body : body === undefined ? undefined : JSON.stringify(body),
  })
  if (!r.ok) {
    let msg = `${r.status} ${r.statusText}`
    try {
      const j = await r.json()
      const d = j.detail
      msg = typeof d === 'string' ? d : d?.message ? `${d.message}` : JSON.stringify(d)
    } catch {
      /* keep status text */
    }
    throw new Error(msg)
  }
  return r.json()
}

export interface AppUpdate {
  current_version: string | null
  latest_version: string | null
  update_available: boolean
  url: string | null
  notes: string
  checked_at: number
  error?: string
}

interface CatalogUpdate {
  models_before: number
  models_after: number
  added: string[]
  dropped: string[]
  message?: string
}

export const api = {
  checkUpdates: (force = false) => req<AppUpdate>('GET', force ? '/api/updates?force=true' : '/api/updates'),
  updateCatalog: () => req<CatalogUpdate>('POST', '/api/catalog/update'),
  resetCatalog: () => req<{ ok: boolean }>('POST', '/api/catalog/reset'),
  get: <T,>(p: string) => req<T>('GET', p),
  post: <T,>(p: string, b?: unknown) => req<T>('POST', p, b ?? {}),
  del: <T,>(p: string) => req<T>('DELETE', p),
  upload: async (file: File | Blob, name = 'recording.webm') => {
    const fd = new FormData()
    fd.append('file', file, file instanceof File ? file.name : name)
    return req<{ path: string; url: string }>('POST', '/api/upload', fd)
  },
}

/** Poll a job until it finishes. */
export function useJob(jobId: string | null, onDone?: (j: Job) => void) {
  const [job, setJob] = useState<Job | null>(null)
  const done = useRef(onDone)
  done.current = onDone
  useEffect(() => {
    if (!jobId) {
      setJob(null)
      return
    }
    let stop = false
    let fails = 0
    setJob(null)
    const tick = async () => {
      try {
        const j = await api.get<Job>(`/api/jobs/${jobId}`)
        if (stop) return
        fails = 0
        setJob(j)
        if (j.status === 'running' || j.status === 'queued') setTimeout(tick, 700)
        else done.current?.(j)
      } catch (e) {
        if (stop) return
        if (++fails >= 8) {
          // engine restarted or job vanished: stop spinning and say so
          const lost: Job = { id: jobId, kind: 'unknown', title: 'Lost track of this task', status: 'error', progress: 0, message: '', result: null, error: `The AI Store engine stopped answering (${String((e as Error).message)}). Try again.`, meta: {} }
          setJob(lost)
          done.current?.(lost)
        } else setTimeout(tick, 1500)
      }
    }
    tick()
    return () => {
      stop = true
    }
  }, [jobId])
  return job
}

export function useFetch<T>(path: string | null, deps: unknown[] = []) {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [n, setN] = useState(0)
  useEffect(() => {
    if (!path) return
    let alive = true
    api
      .get<T>(path)
      .then((d) => alive && (setData(d), setError(null)))
      .catch((e) => alive && setError(String(e.message || e)))
    return () => {
      alive = false
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [path, n, ...deps])
  return { data, error, reload: () => setN((x) => x + 1) }
}

export const gb = (bytes: number) => `${(bytes / 1e9).toFixed(1)} GB`

export interface SetupItem {
  app: string
  model_id: string
  name: string
  installed: boolean
  variant?: string
  variant_label?: string
  disk_gb?: number
  verdict?: Verdict
  license?: Model['license']
  homepage?: string
}

export interface SetupPlan {
  items: SetupItem[]
  to_install: SetupItem[]
  total_gb: number
  non_commercial: string[]
  unsupported: string[]
  ready: boolean
  disk_ok: boolean
  disk_free_gb: number
  hardware: { gpu: string | null; vram_gb: number; tier: Tier; backend: string }
}

export interface Task {
  id: string
  app: string
  category?: string
  title: string
  blurb: string
  route: string
  icon: string
  installed_model: string | null
  installed_name: string | null
  recommended: Omit<SetupItem, 'app' | 'installed'> | null
}

export interface Demo {
  type: 'image' | 'video' | 'audio' | 'text' | 'compare' | 'audio-pair'
  src?: string
  before?: string
  after?: string
  ref_src?: string
  caption?: string
  prompt?: string
  output?: string
  made_on?: string
}
