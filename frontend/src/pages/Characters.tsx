import { useEffect, useState } from 'react'

interface Character {
  id: string
  name: string
  description: string
  voice: string
}

export default function Characters() {
  const [characters, setCharacters] = useState<Character[]>([])

  useEffect(() => {
    fetch('/api/projects')
      .then(response => response.json())
      .then(async projects => {
        if (!projects.length) return
        const response = await fetch(`/api/projects/${projects[0].id}/characters`)
        setCharacters(await response.json())
      })
  }, [])

  return <div className="content">
    <section className="characters-page">
      <div className="section-title">
        <h3>Characters</h3>
        <span>{characters.length} persistent identities</span>
      </div>
      <div className="character-grid">
        {characters.map(character => {
          let voice = ''
          try {
            voice = JSON.parse(character.voice).speaker_id
          } catch {
            voice = 'No voice assigned'
          }
          return <article key={character.id}>
            <div className="character-avatar"><i/><b/></div>
            <h4>{character.name}</h4>
            <p>{character.description || 'Locally generated character'}</p>
            <small>{voice}</small>
          </article>
        })}
      </div>
    </section>
  </div>
}
