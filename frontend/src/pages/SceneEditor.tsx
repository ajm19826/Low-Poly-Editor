import { useEffect, useState } from 'react'
interface Scene { scene_id:string; duration:number; environment:string; characters:{character_id:string; dialogue:string; action:string}[] }
export default function SceneEditor() {
  const [scenes,setScenes]=useState<Scene[]>([])
  useEffect(()=>{fetch('/api/projects').then(r=>r.json()).then(async projects=>{if(!projects.length)return;const p=await (await fetch(`/api/projects/${projects[0].id}`)).json();setScenes(p.data?.scenes||[])})},[])
  return <div className="content"><section className="scene-editor"><div className="section-title"><h3>Scene timeline</h3><span>{scenes.length} scenes</span></div><div className="scene-list">{scenes.map((scene,index)=><article key={scene.scene_id}><div className="scene-number">{index+1}</div><div><h4>{scene.environment.replace('_',' ')}</h4>{scene.characters.map(c=><p key={c.character_id}><b>{c.character_id}</b> · {c.action}<br/><span>“{c.dialogue}”</span></p>)}</div><label>{scene.duration}s</label></article>)}</div></section></div>
}
