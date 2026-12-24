import { api, useFetch, type Job } from './api'

type MusicModel = { id: string; name: string; lyrics: boolean }
type MusicRequest = { model_id: string; prompt: string; lyrics: string; seconds: number }
export type MusicResult = Omit<MusicRequest, 'model_id'> & { audio: string; url: string; note?: string }

export const useMusicModels = (installed: string) => useFetch<MusicModel[]>('/api/music/models', [installed])
export const makeMusic = (request: MusicRequest) => api.post<Job>('/api/music', request)
