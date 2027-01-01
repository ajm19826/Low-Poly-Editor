import { useState } from 'react'
import { Sparkles } from 'lucide-react'
import type { Page } from '../state/store'
import { isStaticDeployment, saveBrowserProject } from '../state/staticApi'

export default function NewVideo({ onCreated, setPage }: { onCreated: () => void; setPage: (page: Page) => void }) {
  const [prompt, setPrompt] = useState('')
  const [genre, setGenre] = useState('Comedy')
  const [duration, setDuration] = useState('30 seconds')
  const [orientation, setOrientation] = useState('Vertical')
  const [plan, setPlan] = useState('')
  const [projectId, setProjectId] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function generatePlan() {
    if (!prompt.trim()) { setError('Describe the story you want to create.'); return }
    setBusy(true)
    setError('')
    try {
      if (isStaticDeployment()) {
        const title = prompt.trim().slice(0, 64)
        const project = saveBrowserProject({ title, description: `${genre} • ${duration} • ${orientation}`, prompt })
        setProjectId(project.id)
        setPlan(`TITLE\n${title}\n\nGENRE\n${genre}\n\nFORMAT\n${duration} • ${orientation}\n\nSTORY PLAN\nScene 1: Opening hook\nScene 2: Character conflict\nScene 3: Comedic reaction\nScene 4: Punchline and final beat`)
        onCreated()
        return
      }
      const title = prompt.trim().slice(0,64) || 'Untitled video'
      const response = await fetch('/api/projects', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({ title, description:`${genre} • ${duration} • ${orientation}`, prompt }) })
      if (!response.ok) throw new Error('Could not create project')
      const project = await response.json()
      const durationSeconds = duration === '15 seconds' ? 15 : duration === '45 seconds' ? 45 : duration === '60 seconds' ? 60 : 30
      await fetch(`/api/projects/${project.id}`, { method:'PATCH', headers:{'Content-Type':'application/json'}, body:JSON.stringify({ data:{duration_seconds:durationSeconds, orientation} }) })
      const generated = await fetch(`/api/projects/${project.id}/generate`, { method:'POST' })
      if (!generated.ok) throw new Error('Could not generate the story plan')
      const full = await generated.json()
      const scenes = full.data?.scenes || []
      setProjectId(project.id)
      setPlan(`TITLE\n${title}\n\nGENRE\n${genre}\n\nFORMAT\n${duration} • ${orientation}\n\nSTORY PLAN\n${scenes.map((scene:any,index:number) => `Scene ${index+1}: ${scene.environment} • ${scene.duration} seconds`).join('\n')}`)
      onCreated()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not generate the story plan')
    } finally { setBusy(false) }
  }

  async function acceptPlan() {
    if (isStaticDeployment()) { setPage('Render Queue'); return }
    if (!projectId) return
    await fetch(`/api/projects/${projectId}`, { method:'PATCH', headers:{'Content-Type':'application/json'}, body:JSON.stringify({ status:'accepted', data:{edited_story_plan:plan} }) })
    setPage('Render Queue')
  }

  async function randomTopic() {
    if (isStaticDeployment()) {
      setPrompt('A strange everyday mystery that changes how people understand ordinary life.')
      return
    }
    try {
      const response = await fetch('/api/ai/random-topic')
      const result = await response.json()
      setPrompt(result.topic)
    } catch {
      setPrompt('Why everyday objects can trigger a strong memory')
    }
  }

  return <div className="content"><section className="simple-create"><div className="simple-input"><p className="eyebrow"><Sparkles size={14}/> AI VIDEO CREATOR</p><h2>What should we make?</h2><textarea className="story-input" value={prompt} onChange={event => setPrompt(event.target.value)} placeholder="A student finds a talking locker in a low-poly school hallway..."/><button className="accept-button" type="button" onClick={randomTopic}>Use a random topic <span>→</span></button><div className="simple-options"><label>Genre<select value={genre} onChange={event => setGenre(event.target.value)}><option>Comedy</option><option>Storytelling</option><option>Educational</option><option>Adventure</option><option>Drama</option><option>Mystery</option><option>Gaming</option></select></label><label>Length<select value={duration} onChange={event => setDuration(event.target.value)}><option>15 seconds</option><option>30 seconds</option><option>45 seconds</option><option>60 seconds</option></select></label><label>Format<select value={orientation} onChange={event => setOrientation(event.target.value)}><option>Vertical</option><option>Horizontal</option></select></label></div>{error && <p className="form-error">{error}</p>}<button className="create-button" disabled={busy} onClick={generatePlan}>{busy ? 'Building story plan...' : 'Generate story plan'} <span>→</span></button></div><div className="plan-panel"><div className="plan-heading"><span>STORY PLAN</span>{plan && <b>Ready to edit</b>}</div><textarea className="plan-editor" value={plan} onChange={event => setPlan(event.target.value)} placeholder="Your editable story plan will appear here."/><button className="accept-button" disabled={!plan} onClick={acceptPlan}>Accept and start creating video <span>→</span></button></div></section></div>
}
