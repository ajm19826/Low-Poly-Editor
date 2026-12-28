interface Project { id: string; title: string; description: string; status: string }

export default function Projects({ projects }: { projects: Project[] }) {
  return <div className="content"><section className="project-page"><div className="section-title"><h3>All projects</h3><span>{projects.length} local</span></div><div className="project-grid">{projects.map(project => <article key={project.id}><div className="thumb"/><h4>{project.title}</h4><p>{project.description}</p><small>{project.status}</small></article>)}</div></section></div>
}
