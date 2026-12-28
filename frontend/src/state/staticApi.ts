export interface BrowserProject {
  id: string
  title: string
  description: string
  prompt: string
  status: string
  data: Record<string, unknown>
  created_at: string
  updated_at: string
}

const STORAGE_KEY = 'low-poly-studio-browser-projects'

export function isStaticDeployment() {
  return !window.location.hostname.includes('localhost') && !window.location.hostname.includes('127.0.0.1')
}

export function getBrowserProjects(): BrowserProject[] {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY) || '[]') as BrowserProject[]
  } catch {
    return []
  }
}

export function saveBrowserProject(project: Omit<BrowserProject, 'id' | 'created_at' | 'updated_at' | 'status' | 'data'>) {
  const now = new Date().toISOString()
  const created: BrowserProject = {
    id: crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}`,
    title: project.title,
    description: project.description,
    prompt: project.prompt,
    status: 'browser-preview',
    data: {
      mode: 'static_preview',
      scenes: [{ scene_id: 'scene_001', duration: 4, environment: 'school_hallway', camera: { shot: 'medium', movement: 'static' }, characters: [] }],
    },
    created_at: now,
    updated_at: now,
  }
  const projects = [created, ...getBrowserProjects()]
  localStorage.setItem(STORAGE_KEY, JSON.stringify(projects))
  return created
}

export async function browserOrApi<T>(path: string, init?: RequestInit): Promise<T> {
  if (isStaticDeployment()) throw new Error('Local production backend unavailable in GitHub Pages static mode')
  const response = await fetch(path, init)
  if (!response.ok) throw new Error(`API request failed: ${response.status}`)
  return response.json() as Promise<T>
}
