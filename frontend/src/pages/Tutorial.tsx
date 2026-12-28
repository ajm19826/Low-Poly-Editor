import { BookOpen, Clapperboard, Mic2, Play, Sparkles, Video } from 'lucide-react'

export default function Tutorial() {
  const steps = [
    { icon: Sparkles, title: '1. Write the story', text: 'Open New Video. Enter a title and describe the setting, characters, conflict, reactions, joke, and ending. Choose a genre.' },
    { icon: Clapperboard, title: '2. Review scenes', text: 'Open Scene Editor to review scene durations, environments, dialogue, actions, expressions, camera shots, transitions, and sound cues.' },
    { icon: Mic2, title: '3. Cast the voices', text: 'Open Voice Library. Choose a natural male, warm female, energetic, or calm narrator Piper configuration and assign it consistently.' },
    { icon: Video, title: '4. Check the 3D preview', text: 'Open 3D Preview to inspect the rig, environment, character motion, facial expression, and camera direction before export.' },
    { icon: Play, title: '5. Render and export', text: 'Open Render Queue and start a local render. Verify H.264 1080x1920 or 1280x720 video, AAC audio, captions, music, and dialogue.' },
  ]

  return <div className="content"><section className="tutorial-page"><div className="tutorial-heading"><BookOpen/><div><p>PRODUCTION GUIDE</p><h2>How to make a low-poly 3D short</h2></div></div><div className="tutorial-layout"><aside><strong>Recommended prompt</strong><p>“A red-shirted student named 67 walks into a low-poly school hallway. Another student warns him about a moving locker. 67 becomes shocked, points, and both characters deliver a fast comedic punchline.”</p></aside><main>{steps.map(({icon: Icon,title,text}) => <article key={title}><div className="tutorial-icon"><Icon/></div><div><h3>{title}</h3><p>{text}</p></div></article>)}</main></div><section className="tutorial-tip"><strong>Short-form tip</strong><p>Use 0.6–2.1 second cuts, alternate close-ups and reaction shots, keep dialogue short, and lower music under speech.</p></section></section></div>
}
