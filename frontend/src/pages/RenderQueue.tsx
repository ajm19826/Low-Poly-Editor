import { useState } from 'react'
import { Play, Download, Bell } from 'lucide-react'
import { isStaticDeployment } from '../state/staticApi'

export default function RenderQueue() {
 const [message,setMessage]=useState('Waiting for an accepted story plan.')
 const [progress,setProgress]=useState(0)
 const [downloadUrl,setDownloadUrl]=useState('')
 async function render(){
  if(isStaticDeployment()){
   setMessage('Local rendering is unavailable on GitHub Pages. Download the desktop app to create and export MP4 videos.')
   setProgress(0)
   return
  }
  const projects=await (await fetch('/api/projects')).json()
  if(!projects.length){setMessage('Create a video first.');return}
  const project=projects[0]
  setMessage(`Creating “${project.title}” • Estimated 3–5 minutes`)
  setProgress(12)
  setDownloadUrl('')
  const response=await fetch(`/api/projects/${project.id}/render`,{method:'POST'})
  const job=await response.json()
  if(job.status==='complete'){
   setProgress(100)
   setMessage(`Video complete • “${project.title}”`)
   const fileName=String(job.path).split(/[\\/]/).pop()
   setDownloadUrl(`/api/exports/${fileName}`)
  }else{
   setProgress(0)
   setMessage(`Creation failed: ${job.error||job.status}`)
  }
 }

 return <div className="content"><section className="video-queue"><div className="queue-card"><div className="queue-top"><div className="render-ring"><Play/></div><div><p>VIDEO CREATION</p><h2>{message}</h2></div></div><div className="progress-track"><div style={{width:`${progress}%`}}/></div><div className="queue-status"><span>{progress ? `${progress}%` : 'Ready'}</span><span>{downloadUrl ? 'Finished' : 'Queue'}</span></div>{downloadUrl ? <div className="completion-actions"><button onClick={()=>window.open(downloadUrl,'_blank')}><Play size={18}/> Play Video</button><a href={downloadUrl} download><Download size={18}/> Download Video</a></div> : <button className="start-render" onClick={render}><Bell size={16}/> Start Video Creation</button>}</div></section></div>
}
