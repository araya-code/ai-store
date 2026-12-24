import { api, type Hardware, type Job, type Model } from './api'

const ISSUES_URL = 'https://github.com/araya-code/ai-store/issues/new'
export const MAX_ISSUE_URL_LENGTH = 7000

export function formatHardware(hw?: Hardware | null): string {
  if (!hw) return 'unknown'
  const gpu = hw.gpu ? `${hw.gpu} (${hw.vram_gb} GB VRAM)` : 'No dedicated GPU (CPU)'
  return `${gpu}, ${hw.ram_gb} GB RAM, ${hw.backend} backend, ${hw.tier} tier, ${hw.os}`
}

/**
 * Reports go to a PUBLIC GitHub issue, so remove what could identify the user before sending:
 * the Windows account name in paths, Hugging Face tokens, and what the user typed (prompts,
 * lyrics, text to speak) inside logged command lines.
 */
export function scrubPrivateData(text: string): string {
  return text
    .replace(/([A-Za-z]:[\\/]+Users[\\/]+)[^\\/\s"':]+/gi, '$1<user>')
    // The user's own files (Pictures, Desktop, ...) can have personal names: keep only AI Store's folders.
    .replace(/(<user>[\\/]+)(?!AppData[\\/]+Local[\\/]+AIStore)[^\s"']+/gi, '$1<private file>')
    .replace(/(\/(?:home|Users)\/)[^/\s"':]+/g, '$1<user>')
    .replace(/\bhf_[A-Za-z0-9]{20,}\b/g, 'hf_<hidden>')
    .replace(
      /(\s(?:-p|--prompt|-n|--negative-prompt|--text|--lyrics|--input-text)\s).*?(?=\s--?[A-Za-z][\w-]*(?:\s|$)|$)/gm,
      '$1<your text, hidden>',
    )
}

const isLowSurrogate = (c: number) => c >= 0xdc00 && c <= 0xdfff

function buildUrlWithTrimmedField(
  baseParams: Record<string, string>,
  fieldKey: string,
  fullText: string,
  maxLength = MAX_ISSUE_URL_LENGTH,
): string {
  const make = (val: string) => {
    const params = new URLSearchParams({ ...baseParams, [fieldKey]: val })
    return `${ISSUES_URL}?${params.toString()}`
  }

  const fullUrl = make(fullText)
  if (fullUrl.length < maxLength) return fullUrl

  const prefix = '... (trimmed)\n'
  let lo = 0
  let hi = fullText.length
  let best = make('')

  while (lo <= hi) {
    const mid = (lo + hi) >> 1
    let tail = mid > 0 ? fullText.slice(-mid) : ''
    if (tail && isLowSurrogate(tail.charCodeAt(0))) tail = tail.slice(1) // never split an emoji
    const candidate = make(tail ? prefix + tail : '')
    if (candidate.length < maxLength) {
      best = candidate
      lo = mid + 1
    } else {
      hi = mid - 1
    }
  }
  return best
}

export function buildBugReportUrl(opts: {
  job: Pick<Job, 'kind' | 'title' | 'error' | 'message' | 'logs'>
  hw?: Hardware | null
  version?: string
}): string {
  const { job, hw, version } = opts
  // job.title can contain the user's prompt or file name, so the public title uses only the job type.
  const label = (job.kind || 'Task').slice(0, 60)
  const what = `A "${label}" job failed`

  const parts: string[] = []
  if (job.logs?.length) parts.push(job.logs.join('\n'))
  if (job.error) parts.push(job.error)
  const rawLogs = scrubPrivateData(parts.join('\n').trim() || job.message || 'No error details')

  return buildUrlWithTrimmedField(
    {
      template: 'bug-report.yml',
      title: `[Bug] ${label} failed`,
      what,
      gpu: formatHardware(hw),
      version: version || 'unknown',
    },
    'logs',
    rawLogs,
  )
}

export function buildModelReviewUrl(opts: {
  model: Pick<Model, 'id' | 'name'>
  stars: number
  review: string
  hw?: Hardware | null
  speed?: string
}): string {
  const { model, stars, review, hw, speed } = opts
  const clampedStars = String(Math.min(5, Math.max(1, Math.round(stars || 5))))
  const hardware = hw
    ? `${hw.gpu || 'CPU'}${hw.vram_gb ? ` (${hw.vram_gb} GB VRAM)` : ''}, ${hw.backend}, ${hw.tier} tier`
    : 'unknown'

  const baseParams: Record<string, string> = {
    template: 'model-review.yml',
    title: `[Review] ${model.name}`,
    model: `${model.name} (${model.id})`,
    stars: clampedStars,
    hardware,
  }
  if (speed?.trim()) baseParams.speed = speed.trim()

  return buildUrlWithTrimmedField(baseParams, 'review', review.trim())
}

export async function getAppVersion(): Promise<string> {
  try {
    const health = await api.get<{ version?: string }>('/api/health')
    if (health?.version) return health.version
  } catch {
    /* ignore */
  }
  const envVersion = (import.meta as { env?: Record<string, string | undefined> }).env?.VITE_APP_VERSION
  return envVersion || 'unknown'
}

export async function openExternalUrl(url: string): Promise<void> {
  if (typeof window !== 'undefined' && '__TAURI_INTERNALS__' in window) {
    try {
      const { openUrl } = await import('@tauri-apps/plugin-opener')
      await openUrl(url)
      return
    } catch {
      /* fall back to browser window.open */
    }
  }
  if (typeof window !== 'undefined') {
    window.open(url, '_blank', 'noopener,noreferrer')
  }
}

export async function reportJobError(job: Job, hw?: Hardware | null): Promise<void> {
  const [resolvedHw, version] = await Promise.all([
    hw !== undefined ? Promise.resolve(hw) : api.get<Hardware>('/api/hardware').catch(() => null),
    getAppVersion(),
  ])
  const url = buildBugReportUrl({ job, hw: resolvedHw, version })
  await openExternalUrl(url)
}
