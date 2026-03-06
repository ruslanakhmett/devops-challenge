import { useEffect, useState } from 'react'

// В development: запросы идут напрямую на backend через CRA proxy из package.json
// В production (Docker+Nginx): backend доступен по /api и проксируется nginx'ом
const API_BASE = process.env.NODE_ENV === 'development' ? '' : '/api'

export default function App() {
  const [backend, setBackend] = useState(null)
  const [cache, setCache] = useState(null)
  const [health, setHealth] = useState(null)
  const [db, setDb] = useState(null)

  useEffect(() => {
    fetch(`${API_BASE}/`)
      .then((r) => r.json())
      .then(setBackend)
      .catch(() => setBackend({ error: 'Backend недоступен' }))
  }, [])

  useEffect(() => {
    fetch(`${API_BASE}/health`)
      .then((r) => r.json())
      .then(setHealth)
      .catch(() => setHealth({ error: 'Health-check не прошёл' }))
  }, [])

  const checkCache = () => {
    fetch(`${API_BASE}/cache/test`)
      .then((r) => r.json())
      .then(setCache)
      .catch(() => setCache({ error: 'Redis недоступен' }))
  }

  const checkDb = () => {
    fetch(`${API_BASE}/db/status`)
      .then((r) => r.json())
      .then(setDb)
      .catch(() => setDb({ error: 'PostgreSQL недоступен' }))
  }

  return (
    <div style={{ maxWidth: 720, margin: '0 auto' }}>
      <h1>DevOps Template — 4 контейнера</h1>
      <p>FastAPI · PostgreSQL · Redis · React</p>

      <section style={{ marginTop: '2rem' }}>
        <h2>Backend (FastAPI)</h2>
        <pre style={{ background: '#16213e', padding: 12, borderRadius: 8 }}>
          {backend ? JSON.stringify(backend, null, 2) : 'Загрузка...'}
        </pre>
      </section>

      <section style={{ marginTop: '1.5rem' }}>
        <h2>Health</h2>
        <pre style={{ background: '#16213e', padding: 12, borderRadius: 8 }}>
          {health ? JSON.stringify(health, null, 2) : 'Загрузка...'}
        </pre>
      </section>

      <section style={{ marginTop: '1.5rem' }}>
        <h2>PostgreSQL</h2>
        <button onClick={checkDb}>Проверить подключение</button>
        {db && (
          <pre style={{ background: '#16213e', padding: 12, borderRadius: 8, marginTop: 8 }}>
            {JSON.stringify(db, null, 2)}
          </pre>
        )}
      </section>

      <section style={{ marginTop: '1.5rem' }}>
        <h2>Redis</h2>
        <button onClick={checkCache}>Проверить кэш (инкремент счётчика)</button>
        {cache && (
          <pre style={{ background: '#16213e', padding: 12, borderRadius: 8, marginTop: 8 }}>
            {JSON.stringify(cache, null, 2)}
          </pre>
        )}
      </section>
    </div>
  )
}

