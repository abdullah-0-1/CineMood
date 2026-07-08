/**
 * Discover Page — Powered by TMDB official trailers.
 * Shows a grid of movies with poster thumbnails. Clicking opens the official
 * YouTube trailer in a new tab (always available worldwide — no embed restrictions).
 */
import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Play, TrendingUp, Film, Filter, ExternalLink } from 'lucide-react'
import client from '../api/client'
import Navbar from '../components/layout/Navbar'
import MoodInputModal from '../components/mood/MoodInputModal'

const GENRES = [
  'All', 'Action', 'Comedy', 'Drama', 'Thriller', 'Horror',
  'Animation', 'Mystery', 'Fantasy', 'Science Fiction',
  'Romance', 'Adventure', 'Crime', 'Family', 'Documentary',
]

export default function Discover() {
  const navigate = useNavigate()
  const [videos, setVideos]               = useState([])
  const [loading, setLoading]             = useState(true)
  const [selectedGenre, setSelectedGenre] = useState('All')
  const [showMoodModal, setShowMoodModal] = useState(false)
  const [moodResult, setMoodResult]       = useState(null)
  const [showPlayer, setShowPlayer]       = useState(false)

  useEffect(() => {
    setLoading(true)
    setVideos([])
    const params = new URLSearchParams({ page: 1 })
    if (selectedGenre !== 'All') params.set('genres', selectedGenre)

    client.get(`/movies/discover?${params}`)
      .then(res => setVideos(res.data.videos || []))
      .catch(() => setVideos([]))
      .finally(() => setLoading(false))
  }, [selectedGenre])

  const handleMoodResult = (result) => {
    setMoodResult(result)
    setShowMoodModal(false)
    setShowPlayer(true)
  }

  return (
    <div className="page-enter" style={{ minHeight: '100vh', background: 'var(--color-bg-base)' }}>
      <Navbar onMoodClick={() => setShowMoodModal(true)} />

      {/* Hero */}
      <div style={{ padding: '120px 0 40px', textAlign: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '10px', marginBottom: '12px' }}>
          <TrendingUp size={20} color="var(--color-accent-amber)" />
          <span style={{ fontSize: '11px', letterSpacing: '0.15em', color: 'var(--color-accent-amber)', textTransform: 'uppercase' }}>
            TMDB • Official Trailers
          </span>
        </div>
        <h1 className="font-serif" style={{ fontSize: '48px', marginBottom: '12px' }}>Discover</h1>
        <p style={{ color: 'var(--color-text-secondary)', fontSize: '15px' }}>
          Browse official trailers — click any card to watch on YouTube.
        </p>
      </div>

      {/* Genre Filter Bar */}
      <div className="container" style={{ marginBottom: '32px' }}>
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', alignItems: 'center' }}>
          <Filter size={14} color="var(--color-text-muted)" />
          {GENRES.map(g => (
            <button
              key={g}
              id={`discover-genre-${g.toLowerCase().replace(/\s/g, '-')}`}
              onClick={() => setSelectedGenre(g)}
              style={{
                padding: '6px 14px',
                borderRadius: '20px',
                fontSize: '12px',
                fontWeight: 500,
                cursor: 'pointer',
                border: selectedGenre === g
                  ? '1px solid var(--color-accent-amber)'
                  : '1px solid var(--color-bg-border)',
                background: selectedGenre === g
                  ? 'rgba(251,191,36,0.12)'
                  : 'var(--color-bg-surface)',
                color: selectedGenre === g
                  ? 'var(--color-accent-amber)'
                  : 'var(--color-text-secondary)',
                transition: 'all 0.2s',
              }}
            >
              {g}
            </button>
          ))}
        </div>
      </div>

      {/* Video Grid */}
      <div className="container" style={{ paddingBottom: '80px' }}>
        {loading ? (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '20px' }}>
            {[...Array(12)].map((_, i) => (
              <div key={i} className="skeleton" style={{ aspectRatio: '2/3', borderRadius: '12px' }} />
            ))}
          </div>
        ) : videos.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '60px', color: 'var(--color-text-muted)' }}>
            <Film size={48} style={{ marginBottom: '16px', opacity: 0.4 }} />
            <p>No movies found for this genre. Try another!</p>
          </div>
        ) : (
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
            gap: '20px',
          }}>
            {videos.map(video => (
              <DiscoverCard
                key={video.tmdb_id}
                video={video}
                onMovieClick={(tmdbId) => navigate(`/movies/${tmdbId}`)}
              />
            ))}
          </div>
        )}
      </div>

      {showMoodModal && (
        <MoodInputModal
          prefillText=""
          onClose={() => setShowMoodModal(false)}
          onResult={handleMoodResult}
        />
      )}
    </div>
  )
}

/** Individual TMDB movie trailer card */
function DiscoverCard({ video, onMovieClick }) {
  const [hovered, setHovered] = useState(false)

  const watchUrl = video.youtube_watch_url || video.youtube_search_url
  const thumb    = video.poster_path || video.backdrop_path
  const hasTrailer = !!video.youtube_key

  const handleClick = () => {
    if (watchUrl) window.open(watchUrl, '_blank', 'noopener')
  }

  return (
    <div
      id={`discover-card-${video.tmdb_id}`}
      style={{
        borderRadius: '12px',
        overflow: 'hidden',
        background: 'var(--color-bg-surface)',
        border: '1px solid var(--color-bg-border)',
        transition: 'transform 0.2s, box-shadow 0.2s',
        cursor: 'pointer',
      }}
      onMouseEnter={e => {
        setHovered(true)
        e.currentTarget.style.transform = 'translateY(-4px)'
        e.currentTarget.style.boxShadow = '0 12px 40px rgba(0,0,0,0.4)'
      }}
      onMouseLeave={e => {
        setHovered(false)
        e.currentTarget.style.transform = 'translateY(0)'
        e.currentTarget.style.boxShadow = 'none'
      }}
      onClick={handleClick}
    >
      {/* Poster Thumbnail */}
      <div style={{ position: 'relative', aspectRatio: '2/3', overflow: 'hidden' }}>
        {thumb ? (
          <img
            src={thumb}
            alt={video.title}
            style={{
              width: '100%', height: '100%', objectFit: 'cover',
              transition: 'transform 0.3s',
              transform: hovered ? 'scale(1.04)' : 'scale(1)',
            }}
          />
        ) : (
          <div style={{
            width: '100%', height: '100%', background: 'var(--color-bg-elevated)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
          }}>
            <Film size={40} color="var(--color-text-muted)" />
          </div>
        )}

        {/* Play Overlay */}
        <div style={{
          position: 'absolute', inset: 0,
          background: hovered ? 'rgba(0,0,0,0.55)' : 'rgba(0,0,0,0.2)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
          transition: 'background 0.2s',
        }}>
          <div style={{
            width: '52px', height: '52px', borderRadius: '50%',
            background: hasTrailer ? 'rgba(251,191,36,0.92)' : 'rgba(120,120,120,0.7)',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            opacity: hovered ? 1 : 0.7,
            transition: 'opacity 0.2s, transform 0.2s',
            transform: hovered ? 'scale(1.1)' : 'scale(1)',
          }}>
            <Play size={22} color="#000" fill="#000" />
          </div>
        </div>

        {/* Trailer / Search badge */}
        <span style={{
          position: 'absolute', top: '8px', left: '8px',
          background: hasTrailer ? 'rgba(251,191,36,0.92)' : 'rgba(120,120,120,0.85)',
          color: '#000',
          padding: '2px 8px', borderRadius: '4px',
          fontSize: '10px', fontWeight: 700, letterSpacing: '0.05em',
          pointerEvents: 'none',
        }}>
          {hasTrailer ? 'TRAILER' : 'SEARCH'}
        </span>
      </div>

      {/* Card Info */}
      <div style={{ padding: '12px' }}>
        <p style={{
          fontSize: '13px', fontWeight: 600,
          color: 'var(--color-text-primary)',
          marginBottom: '4px',
          display: '-webkit-box', WebkitLineClamp: 2,
          WebkitBoxOrient: 'vertical', overflow: 'hidden',
        }}>
          {video.title}
        </p>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span style={{ fontSize: '11px', color: 'var(--color-text-muted)' }}>
            {video.year && `${video.year} · `}★ {video.rating}
          </span>
          <button
            onClick={(e) => { e.stopPropagation(); onMovieClick(video.tmdb_id) }}
            style={{
              fontSize: '11px', color: 'var(--color-accent-amber)',
              background: 'none', border: 'none', cursor: 'pointer', padding: 0,
              display: 'flex', alignItems: 'center', gap: '3px',
            }}
          >
            Info <ExternalLink size={10} />
          </button>
        </div>
      </div>
    </div>
  )
}
