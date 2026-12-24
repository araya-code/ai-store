import { AudioLines, Clapperboard, Cpu, Eraser, House, Image as ImageIcon, LayoutGrid, Library, MessageSquare, Music, Settings as SettingsIcon, Workflow } from 'lucide-react'
import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import { api, useFetch, type AppUpdate, type Hardware, type Model, type Settings } from './api'
import ChatPage from './pages/Chat'
import HomePage from './pages/Home'
import ImagePage from './pages/ImageStudio'
import ImageToolsPage from './pages/ImageTools'
import MusicStudio from './pages/MusicStudio'
import ImageEditPanel from './pages/ImageEdit'
import LibraryPage from './pages/Library'
import ModelPage from './pages/ModelDetail'
import PipelinesPage from './pages/Pipelines'
import SettingsPage from './pages/Settings'
import StorePage from './pages/Store'
import VideoPage from './pages/VideoStudio'
import VoicePage from './pages/VoiceStudio'
import { Button, Modal, TIER_LABEL, cx } from './ui'
import Welcome, { needsWelcome } from './Welcome'

export type Route = { page: string; id?: string }

interface Ctx {
  route: Route
  go: (r: Route) => void
  hw: Hardware | null
  models: Model[]
  reloadCatalog: () => void
  settings: Settings | null
  reloadSettings: () => void
  update: AppUpdate | null
  setUpdate: (update: AppUpdate) => void
}

const AppCtx = createContext<Ctx>(null as unknown as Ctx)
export const useApp = () => useContext(AppCtx)

const NAV = [
  { page: 'home', label: 'Home', icon: House },
  { page: 'store', label: 'Store', icon: LayoutGrid },
  { page: 'library', label: 'My models', icon: Library },
  { page: 'chat', label: 'Chat', icon: MessageSquare },
  { page: 'image', label: 'Image Studio', icon: ImageIcon },
  { page: 'image-tools', label: 'Image Tools', icon: Eraser },
  { page: 'video', label: 'Video Studio', icon: Clapperboard },
  { page: 'voice', label: 'Voice Studio', icon: AudioLines },
  { page: 'music', label: 'Music Studio', icon: Music },
  { page: 'pipelines', label: 'Pipelines', icon: Workflow },
  { page: 'settings', label: 'Settings', icon: SettingsIcon },
]

function parseHash(): Route {
  const [page, id] = location.hash.replace(/^#\/?/, '').split('/')
  return { page: page || 'home', id: id ? decodeURIComponent(id) : undefined }
}

export default function App() {
  const [route, setRoute] = useState<Route>(parseHash)
  const catalog = useFetch<{ models: Model[]; hardware: Hardware }>('/api/catalog')
  const settings = useFetch<Settings>('/api/settings')
  const [engineDown, setEngineDown] = useState(false)
  const [showWelcome, setShowWelcome] = useState(needsWelcome)
  const [update, setUpdate] = useState<AppUpdate | null>(null)
  const [dismissed, setDismissed] = useState(() => localStorage.getItem('dismissedUpdate'))

  useEffect(() => {
    const delays = [1000, 2000, 4000, 8000]
    const ERROR_RETRY_MS = 5 * 60_000
    const MAX_ERROR_RETRIES = 12
    const OK_RECHECK_MS = 6 * 60 * 60_000
    let cancelled = false
    let timer: ReturnType<typeof setTimeout>
    let errorRetries = 0
    function check(attempt: number) {
      api.checkUpdates().then((info) => {
        if (cancelled) return
        if (info.error) {
          if (errorRetries < MAX_ERROR_RETRIES) {
            errorRetries++
            timer = setTimeout(() => check(0), ERROR_RETRY_MS)
          }
          return
        }
        errorRetries = 0
        setUpdate(info)
        timer = setTimeout(() => check(0), OK_RECHECK_MS)
      }).catch(() => {
        if (cancelled) return
        if (attempt < delays.length) timer = setTimeout(() => check(attempt + 1), delays[attempt])
        else if (errorRetries < MAX_ERROR_RETRIES) {
          errorRetries++
          timer = setTimeout(() => check(0), ERROR_RETRY_MS)
        }
      })
    }
    check(0)
    return () => {
      cancelled = true
      clearTimeout(timer)
    }
  }, [])

  useEffect(() => {
    const on = () => setRoute(parseHash())
    window.addEventListener('hashchange', on)
    return () => window.removeEventListener('hashchange', on)
  }, [])
  useEffect(() => setEngineDown(!!catalog.error), [catalog.error])

  const go = (r: Route) => {
    location.hash = `/${r.page}${r.id ? '/' + encodeURIComponent(r.id) : ''}`
  }
  const ctx: Ctx = {
    route,
    go,
    hw: catalog.data?.hardware ?? null,
    models: catalog.data?.models ?? [],
    reloadCatalog: catalog.reload,
    settings: settings.data,
    reloadSettings: settings.reload,
    update,
    setUpdate,
  }
  const hw = ctx.hw

  let page: ReactNode
  switch (route.page) {
    case 'model':
      page = <ModelPage key={route.id} id={route.id!} />
      break
    case 'library':
      page = <LibraryPage />
      break
    case 'store':
      page = <StorePage />
      break
    case 'image-tools':
      page = <ImageToolsPage key={route.id ?? ''} initialTool={route.id} />
      break
    case 'video':
      page = <VideoPage />
      break
    case 'music':
      page = <MusicStudio />
      break
    case 'voice':
      page = <VoicePage key={route.id ?? ''} initialTab={route.id} />
      break
    case 'image':
      page = (
        <>
          <ImageModeTabs edit={route.id === 'edit'} />
          {route.id === 'edit' ? <ImageEditPanel /> : <ImagePage />}
        </>
      )
      break
    case 'chat':
      page = <ChatPage key={route.id ?? ''} preselect={route.id} />
      break
    case 'pipelines':
      page = <PipelinesPage openId={route.id} />
      break
    case 'settings':
      page = <SettingsPage />
      break
    default:
      page = <HomePage />
  }

  return (
    <AppCtx.Provider value={ctx}>
      <div className="flex h-full">
        <aside className="flex w-56 shrink-0 flex-col border-r border-line bg-panel">
          <div className="flex items-center gap-2.5 px-5 py-5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-gradient-to-br from-accent to-accent-2 text-sm font-bold text-white">AI</div>
            <div>
              <div className="text-[15px] font-semibold leading-tight">AI Store</div>
              <div className="text-[11px] text-muted">offline models</div>
            </div>
          </div>
          <nav className="flex-1 space-y-0.5 px-3">
            {NAV.map((n) => {
              const active = route.page === n.page || (n.page === 'store' && route.page === 'model')
              return (
                <button
                  key={n.page}
                  onClick={() => go({ page: n.page })}
                  className={cx(
                    'flex w-full items-center gap-3 rounded-lg px-3 py-2 text-sm transition',
                    active ? 'bg-accent/15 text-text' : 'text-muted hover:bg-panel-2 hover:text-text',
                  )}
                >
                  <n.icon size={17} className={active ? 'text-accent' : ''} />
                  {n.label}
                </button>
              )
            })}
          </nav>
          {hw && (
            <button onClick={() => go({ page: 'home' })} className="m-3 rounded-xl border border-line bg-panel-2 p-3 text-left">
              <div className="mb-1 flex items-center gap-2 text-xs text-muted">
                <Cpu size={13} /> Your PC
              </div>
              <div className="truncate text-xs font-medium">{hw.gpu ?? 'No graphics card'}</div>
              <div className="text-[11px] text-muted">
                {hw.vram_gb} GB VRAM · {hw.ram_gb} GB RAM
              </div>
              <div className="mt-2 inline-block rounded-md bg-accent/20 px-2 py-0.5 text-[11px] font-semibold text-[#c4bbff]">
                {TIER_LABEL[hw.tier]} tier
              </div>
            </button>
          )}
        </aside>
        <div className="flex min-w-0 flex-1 flex-col">
          {update?.update_available && update.url && update.latest_version && update.latest_version !== dismissed && (
            <div className="flex items-center gap-2 border-b border-line bg-accent/10 px-6 py-2 text-sm">
              AI Store {update.latest_version} is available —
              <a className="font-medium underline" href={update.url} target="_blank" rel="noreferrer">Download</a>
              <button className="ml-auto text-xs text-muted hover:text-text" onClick={() => {
                setDismissed(update.latest_version)
                localStorage.setItem('dismissedUpdate', update.latest_version!)
              }}>Dismiss</button>
            </div>
          )}
          <main className="scroll-thin flex-1 overflow-y-auto">{engineDown ? <EngineDown onRetry={catalog.reload} /> : page}</main>
        </div>
      </div>
      {settings.data && !settings.data.accepted_disclaimer && <Disclaimer onAccept={settings.reload} />}
      {showWelcome && settings.data?.accepted_disclaimer && <Welcome onDone={() => setShowWelcome(false)} />}
    </AppCtx.Provider>
  )
}

function EngineDown({ onRetry }: { onRetry: () => void }) {
  return (
    <div className="mx-auto max-w-md p-16 text-center">
      <h2 className="mb-2 text-lg font-semibold">The AI Store engine is not running</h2>
      <p className="mb-6 text-sm text-muted">
        Start it with <code className="rounded bg-panel-2 px-1.5 py-0.5">uv run aistore-engine serve</code> in the engine folder.
      </p>
      <Button onClick={onRetry}>Retry</Button>
    </div>
  )
}

function Disclaimer({ onAccept }: { onAccept: () => void }) {
  const [ok, setOk] = useState(false)
  return (
    <Modal title="Before you start" onClose={() => {}} required>
      <div className="space-y-3 text-sm leading-relaxed text-muted">
        <p className="text-text">AI Store is a free, non-commercial launcher for open-source AI models.</p>
        <ul className="list-disc space-y-1.5 pl-5">
          <li>Models are downloaded directly from their authors on Hugging Face. AI Store does not host, own or modify them.</li>
          <li>
            Every model has its own license. <b className="text-text">Many are non-commercial</b>; some have revenue caps or region limits. You are
            responsible for following them.
          </li>
          <li>Everything runs on your PC. Nothing you type, say or generate is uploaded.</li>
          <li>Do not use voice or face tools to impersonate real people without their consent. In many countries this is illegal.</li>
          <li>AI Store is provided “as is”, without warranty, and its authors accept no liability for how models or their outputs are used.</li>
        </ul>
        <label className="flex items-center gap-2 pt-2 text-text">
          <input type="checkbox" checked={ok} onChange={(e) => setOk(e.target.checked)} /> I understand and agree
        </label>
        <div className="flex justify-end pt-2">
          <Button disabled={!ok} onClick={() => api.post('/api/settings', { accepted_disclaimer: true }).then(onAccept)}>
            Continue
          </Button>
        </div>
      </div>
    </Modal>
  )
}

/** Image Studio: make a new picture, or change an existing one with an instruction. */
function ImageModeTabs({ edit }: { edit: boolean }) {
  const { go } = useApp()
  const tab = (on: boolean) => cx('rounded-lg px-4 py-1.5 text-sm transition', on ? 'bg-accent/20 text-text' : 'text-muted hover:text-text')
  return (
    <div className="mx-auto flex max-w-7xl gap-1 px-8 pt-6">
      <button className={tab(!edit)} onClick={() => go({ page: 'image' })}>Create</button>
      <button className={tab(edit)} onClick={() => go({ page: 'image', id: 'edit' })}>Edit a photo</button>
    </div>
  )
}
