/**
 * SearchOverlay — Full-screen cinematic search modal.
 * Opens on Cmd/Ctrl+K or clicking the search icon in Navbar.
 * Debounced 300ms search-as-you-type against TMDB's native search index.
 * Clicking a result navigates to that movie's detail page.
 */
import { useState, useEffect, useRef, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { Search, X, Star, Film } from 'lucide-react'
import client from '../../api/client'

function useDebounce(value, delay) {
  const [debounced, setDebounced] = useState(value)
  useEffect(() => {
    const t = setTimeout(() => setDebounced(value), delay)
    return () => clearTimeout(t)
  }, [value, delay])
  return debounced
}

export default function SearchOverlay({ onClose }) {
  const navigate    = useNavigate()
  const inputRef    = useRef(null)
  const [query, setQuery]     = useState('')
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [selected, setSelected] = useState(0)

  const debouncedQuery = useDebounce(query.trim(), 300)

  // Auto-focus input on open
  useEffect(() => {
    inputRef.current?.focus()
  }, [])

  // Close on Escape
  useEffect(() => {
    const handler = (e) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [onClose])

  // Keyboard navigation
  useEffect(() => {
    const handler = (e) => {
      if (!results.length) return
      if (e.key === 'ArrowDown') { e.preventDefault(); setSelected(s => Math.min(s + 1, results.length - 1)) }
      if (e.key === 'ArrowUp')   { e.preventDefault(); setSelected(s => Math.max(s - 1, 0)) }
      if (e.key === 'Enter')     { e.preventDefault(); goToMovie(results[selected]) }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [results, selected])

  // Fetch results on debounced query change
  useEffect(() => {
    if (!debouncedQuery || debouncedQuery.length < 2) {
      setResults([])
      return
    }
    setLoading(true)
    client.get(`/movies/search?q=${encodeURIComponent(debouncedQuery)}`)
      .then(res => { setResults(res.data.results || []); setSelected(0) })
      .catch(() => setResults([]))
      .finally(() => setLoading(false))
  }, [debouncedQuery])

  const goToMovie = (movie) => {
    if (!movie?.tmdb_id) return
    onClose()
    navigate(`/movies/${movie.tmdb_id}`)
  }

  return (
    // Backdrop
    <div
      onClick={onClose}
      style={{
        position: 'fixed', inset: 0, zIndex: 1000,
        background: 'rgba(0,0,0,0.8)',
        backdropFilter: 'blur(8px)',
        display: 'flex', alignItems: 'flex-start', justifyContent: 'center',
        paddingTop: '80px',
        animation: 'fadeIn 0.15s ease',
      }}
    >
      {/* Modal panel */}
      <div
        onClick={e => e.stopPropagation()}
        style={{
          width: '100%', maxWidth: '640px', margin: '0 16px',
          background: 'var(--color-bg-surface)',
          border: '1px solid var(--color-bg-border)',
          borderRadius: '16px',
          overflow: 'hidden',
          boxShadow: '0 32px 80px rgba(0,0,0,0.7)',
        }}
      >
        {/* Search Input */}
        <div style={{
          display: 'flex', alignItems: 'center', gap: '12px',
          padding: '16px 20px',
          borderBottom: results.length ? '1px solid var(--color-bg-border)' : 'none',
        }}>
          <Search size={20} color="var(--color-accent-amber)" style={{ flexShrink: 0 }} />
          <input
            ref={inputRef}
            id="search-input"
            value={query}
            onChange={e => setQuery(e.target.value)}
            placeholder="Search movies, directors, actors..."
            style={{
              flex: 1, background: 'none', border: 'none', outline: 'none',
              fontSize: '17px', color: 'var(--color-text-primary)',
              fontFamily: 'inherit',
            }}
          />
          {loading && (
            <div style={{
              width: '16px', height: '16px', borderRadius: '50%',
              border: '2px solid var(--color-bg-border)',
              borderTopColor: 'var(--color-accent-amber)',
              animation: 'spin 0.6s linear infinite',
              flexShrink: 0,
            }} />
          )}
          <button onClick={onClose} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: '4px', color: 'var(--color-text-muted)' }}>
            <X size={18} />
          </button>
        </div>

        {/* Results */}
        {results.length > 0 && (
          <div style={{ maxHeight: '480px', overflowY: 'auto' }}>
            {results.map((movie, i) => (
              <div
                key={movie.tmdb_id}
                id={`search-result-${movie.tmdb_id}`}
                onClick={() => goToMovie(movie)}
                style={{
                  display: 'flex', alignItems: 'center', gap: '14px',
                  padding: '12px 20px',
                  cursor: 'pointer',
                  background: selected === i ? 'var(--color-bg-elevated)' : 'transparent',
                  transition: 'background 0.1s',
                  borderBottom: i < results.length - 1 ? '1px solid rgba(255,255,255,0.04)' : 'none',
                }}
                onMouseEnter={() => setSelected(i)}
              >
                {/* Poster thumbnail */}
                <div style={{
                  width: '40px', height: '60px', flexShrink: 0,
                  borderRadius: '6px', overflow: 'hidden',
                  background: 'var(--color-bg-elevated)',
                }}>
                  {movie.poster_path ? (
                    <img src={movie.poster_path} alt={movie.title}
                      style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                  ) : (
                    <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                      <Film size={16} color="var(--color-text-muted)" />
                    </div>
                  )}
                </div>

                {/* Info */}
                <div style={{ flex: 1, minWidth: 0 }}>
                  <p style={{
                    fontSize: '14px', fontWeight: 600,
                    color: 'var(--color-text-primary)',
                    marginBottom: '3px',
                    whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis',
                  }}>
                    {movie.title}
                  </p>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    {movie.year && (
                      <span style={{ fontSize: '12px', color: 'var(--color-text-muted)' }}>
                        {movie.year}
                      </span>
                    )}
                    {movie.rating > 0 && (
                      <span style={{ fontSize: '12px', color: 'var(--color-accent-amber)', display: 'flex', alignItems: 'center', gap: '3px' }}>
                        <Star size={10} fill="currentColor" /> {movie.rating}
                      </span>
                    )}
                  </div>
                  {movie.overview && (
                    <p style={{
                      fontSize: '11px', color: 'var(--color-text-muted)',
                      marginTop: '3px',
                      display: '-webkit-box', WebkitLineClamp: 1,
                      WebkitBoxOrient: 'vertical', overflow: 'hidden',
                    }}>
                      {movie.overview}
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Empty state */}
        {!loading && query.length >= 2 && results.length === 0 && (
          <div style={{ padding: '32px', textAlign: 'center', color: 'var(--color-text-muted)', fontSize: '14px' }}>
            No results for "{query}"
          </div>
        )}

        {/* Hint when idle */}
        {query.length < 2 && !loading && (
          <div style={{ padding: '20px', textAlign: 'center', color: 'var(--color-text-muted)', fontSize: '12px' }}>
            Type at least 2 characters · <kbd style={{ background: 'var(--color-bg-elevated)', padding: '2px 6px', borderRadius: '4px', fontSize: '11px' }}>↑↓</kbd> to navigate · <kbd style={{ background: 'var(--color-bg-elevated)', padding: '2px 6px', borderRadius: '4px', fontSize: '11px' }}>Enter</kbd> to open · <kbd style={{ background: 'var(--color-bg-elevated)', padding: '2px 6px', borderRadius: '4px', fontSize: '11px' }}>Esc</kbd> to close
          </div>
        )}
      </div>
    </div>
  )
}
