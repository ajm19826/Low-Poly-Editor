import { useEffect, useState } from 'react'
import { Box, Clapperboard, FolderOpen, Gamepad2, Home, Library, Mic2, Settings, SlidersHorizontal, Sparkles, Users, BookOpen } from 'lucide-react'
import { useAppStore, type Page } from './state/store'
import NewVideo from './pages/NewVideo'
import Projects from './pages/Projects'
import LowPolyPreview from './preview/LowPolyPreview'
import Characters from './pages/Characters'
import VoiceLibrary from './pages/VoiceLibrary'
import SceneEditor from './pages/SceneEditor'
import RenderQueue from './pages/RenderQueue'
import Tutorial from './pages/Tutorial'
import { getBrowserProjects, isStaticDeployment } from './state/staticApi'

interface Project { id: string; title: string; description: string; status: string }

const nav: { label: Page; icon: typeof Home }[] = [
  ['Home', Home], ['New Video', Sparkles], ['Projects', FolderOpen], ['Characters', Users],
  ['Voice Library', Mic2], ['Scene Editor', Clapperboard], ['3D Preview', Box], ['Render Queue', Gamepad2],
  ['Tutorial', BookOpen], ['Asset Library', Library], ['Settings', Settings], ['Model Manager', SlidersHorizontal],
].map(([label, icon]) => ({ label: label as Page, icon: icon as typeof Home }))

export default function App() {
  const { page, setPage } = useAppStore()
  const [projects, setProjects] = useState<Project[]>([])

  async function loadProjects() {
    if (isStaticDeployment()) {
      setProjects(getBrowserProjects())
      return
    }
    try {
      const response = await fetch('/api/projects')
      setProjects(await response.json())
    } catch {
      setProjects([])
    }
  }

  useEffect(() => { loadProjects() }, [])

  let content
  if (page === 'Home') content = <HomeView projects={projects} setPage={setPage}/>
  else if (page === 'New Video') content = <NewVideo onCreated={loadProjects} setPage={setPage}/>
  else if (page === 'Projects') content = <Projects projects={projects}/>
  else if (page === 'Characters') content = <Characters/>
  else if (page === 'Voice Library') content = <VoiceLibrary/>
  else if (page === 'Scene Editor') content = <SceneEditor/>
  else if (page === 'Render Queue') content = <RenderQueue/>
  else if (page === '3D Preview') content = <div className="preview-canvas"><LowPolyPreview/></div>
  else if (page === 'Tutorial') content = <Tutorial/>
  else content = <section className="placeholder"><Sparkles/><h2>{page}</h2><p>This workspace is ready for the next production stage.</p></section>

  return <div className="app-shell">
    <aside>
      <div className="brand"><div className="brand-mark"><Clapperboard size={20}/></div><div><strong>Low Poly</strong><span>Studio</span></div></div>
      <nav>{nav.map(({ label, icon: Icon }) => <button className={page === label ? 'active' : ''} key={label} onClick={() => setPage(label)}><Icon size={18}/><span>{label}</span></button>)}</nav>
      <div className="storage"><span>Local storage</span><b>{projects.length} project{projects.length === 1 ? '' : 's'}</b></div>
    </aside>
    <main>
      <header><div><p>WORKSPACE</p><h1>{page}</h1></div><button className="outline">{isStaticDeployment() ? 'Browser Preview' : 'Offline'}</button></header>
      {content}
    </main>
  </div>
}

function HomeView({ projects, setPage }: { projects: Project[]; setPage: (page: Page) => void }) {
  return <div className="content"><section className="hero"><div><p className="eyebrow"><Sparkles size={14}/> AI VIDEO PRODUCTION</p><h2>Turn an idea into an<br/><em>animated story.</em></h2><p>Write, direct, voice, animate, and render from one local workspace.</p><button onClick={() => setPage('New Video')}>Create new video <span>→</span></button></div><div className="hero-art"><div className="poly-character"><i/><b/><span/></div></div></section><section className="recent"><div className="section-title"><h3>Recent projects</h3><button onClick={() => setPage('Projects')}>View all</button></div><div className="project-grid">{projects.length ? projects.map(p => <article key={p.id}><div className="thumb"/><h4>{p.title}</h4><p>{p.description || 'No description'}</p></article>) : <div className="empty"><FolderOpen/><h4>No projects yet</h4><p>Create your first low-poly video.</p></div>}</div></section></div>
}
