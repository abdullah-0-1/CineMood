import { useState, useEffect, useRef } from 'react'
import { X, Heart, Bookmark, ExternalLink, ChevronDown } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { useMoodPlayer } from '../../hooks/useMoodPlayer'
import client from '../../api/client'

export default function MoodPlayer({ movies, emotion, genreTags, onClose }) {
  const navigate = useNavigate()
  const { currentMovie, currentIndex, goNext, goPrev, isLast, progress } = useMoodPlayer(movies)
  const [liked, setLiked] = useState(new Set())
  const [watchlisted, setWatchlisted] = useState(new Set())

  /* Keyboard navigation only — no wheel capture, no body lock */
  useEffect(() => {
    const h = (e) => {
      if (e.key === 'ArrowDown' || e.key === 'PageDown') goNext()
      if (e.key === 'ArrowUp' || e.key === 'PageUp') goPrev()
      if (e.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  }, [goNext, goPrev, onClose])

  if (!currentMovie) return null

  const toggleLike = async (id) => {
    setLiked(p => { const n = new Set(p); n.has(id) ? n.delete(id) : n.add(id); return n })
    try { await client.post(`/preferences/like/${id}`) } catch { }
  }
  const toggleWatchlist = async (id) => {
    setWatchlisted(p => { const n = new Set(p); n.has(id) ? n.delete(id) : n.add(id); return n })
    try { await client.post(`/preferences/watchlist/${id}`) } catch { }
  }

  const isLiked = liked.has(currentMovie.tmdb_id)
  const isWatchlisted = watchlisted.has(currentMovie.tmdb_id)
  const emotionLabel = emotion.charAt(0).toUpperCase() + emotion.slice(1)
  const tagsLabel = genreTags.slice(0, 2).map(t => t[0].toUpperCase() + t.slice(1)).join(' & ')

  return (
    <div id="mood-player" style={{
      position: 'fixed', inset: 0, zIndex: 600,
      background: '#000', overflow: 'hidden',
      display: 'flex', alignItems: 'stretch',
    }}>

      {/* Blurred backdrop image */}
      {currentMovie.backdrop_path && (
        <img src={currentMovie.backdrop_path} alt="" style={{
          position: 'absolute', inset: 0, width: '100%', height: '100%',
          objectFit: 'cover', filter: 'blur(30px) brightness(0.22)',
          transform: 'scale(1.1)', zIndex: 0, pointerEvents: 'none',
        }} />
      )}

      {/* ── LEFT PANEL ─────────────────────────────────────────────────── */}
      <div style={{
        position: 'relative', zIndex: 10,
        width: '210px', flexShrink: 0,
        display: 'flex', flexDirection: 'column',
        justifyContent: 'center', gap: '28px',
        padding: '28px 20px',
        background: 'linear-gradient(90deg, rgba(0,0,0,0.55) 0%, transparent 100%)',
      }}>
        {/* Close button */}
        <div>
          <button
            id="mood-player-close"
            onClick={onClose}
            style={{
              display: 'flex', alignItems: 'center', gap: '8px',
              color: '#fff', background: 'rgba(255,255,255,0.1)',
              border: '1px solid rgba(255,255,255,0.15)',
              borderRadius: '20px', padding: '8px 16px',
              cursor: 'pointer', fontSize: '13px',
              backdropFilter: 'blur(10px)', marginBottom: '24px',
            }}
          >
            <X size={15} /> Close
          </button>

          {/* Emotion card */}
          <div style={{
            background: 'rgba(0,0,0,0.45)', backdropFilter: 'blur(14px)',
            border: '1px solid rgba(255,255,255,0.08)',
            borderRadius: '14px', padding: '14px 16px',
          }}>
            <div style={{ fontSize: '10px', color: 'rgba(255,255,255,0.38)', textTransform: 'uppercase', letterSpacing: '0.1em', marginBottom: '8px' }}>
              Mood Detected
            </div>
            <div style={{ fontSize: '18px', color: 'var(--color-accent-amber)', fontWeight: 700, fontFamily: 'DM Serif Display, serif', marginBottom: '6px' }}>
              ✦ {emotionLabel}
            </div>
            <div style={{ fontSize: '12px', color: 'rgba(255,255,255,0.5)', lineHeight: 1.4 }}>
              {tagsLabel} picks
            </div>
          </div>
        </div>

        {/* Counter */}
        <div style={{ fontSize: '13px', color: 'rgba(255,255,255,0.3)', fontFamily: 'monospace' }}>
          {currentIndex + 1} / {movies.length}
        </div>
      </div>

      {/* ── CENTER — video, full height ─────────────────────────────────── */}
      <div style={{
        position: 'relative', zIndex: 5,
        flex: 1,
        display: 'flex', alignItems: 'center', justifyContent: 'center',
        overflow: 'hidden',
      }}>
        {currentMovie.trailer_url ? (
          <iframe
            key={currentMovie.tmdb_id}
            src={currentMovie.trailer_url}
            allow="autoplay; encrypted-media"
            allowFullScreen
            title={currentMovie.title}
            style={{
              height: '100vh',
              width: 'calc(100vh * 9 / 16)',
              maxWidth: '100%',
              border: 'none', display: 'block',
            }}
          />
        ) : (
          <div style={{ color: 'rgba(255,255,255,0.3)', fontSize: '14px' }}>No clip available</div>
        )}
      </div>

      {/* ── RIGHT PANEL ─────────────────────────────────────────────────── */}
      <div style={{
        position: 'relative', zIndex: 10,
        width: '190px', flexShrink: 0,
        display: 'flex', flexDirection: 'column',
        justifyContent: 'center', alignItems: 'center',
        gap: '32px',
        padding: '28px 16px',
        background: 'linear-gradient(270deg, rgba(0,0,0,0.55) 0%, transparent 100%)',
      }}>

        {/* Action buttons: Like, List, Next */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '22px', alignItems: 'center' }}>
          <ActionBtn
            id={`player-like-${currentMovie.tmdb_id}`}
            icon={<Heart size={22} fill={isLiked ? 'currentColor' : 'none'} />}
            label={isLiked ? 'Liked' : 'Like'}
            color={isLiked ? '#e74c3c' : '#fff'}
            onClick={() => toggleLike(currentMovie.tmdb_id)}
          />
          <ActionBtn
            id={`player-save-${currentMovie.tmdb_id}`}
            icon={<Bookmark size={22} fill={isWatchlisted ? 'currentColor' : 'none'} />}
            label={isWatchlisted ? 'Saved' : 'List'}
            color={isWatchlisted ? 'var(--color-accent-amber)' : '#fff'}
            onClick={() => toggleWatchlist(currentMovie.tmdb_id)}
          />
          <ActionBtn
            icon={<ChevronDown size={22} style={{ animation: 'moodBob 2s ease-in-out infinite' }} />}
            label="Next"
            color="#fff"
            onClick={goNext}
            disabled={isLast}
          />
        </div>

        {/* Movie info card + Open Movie button */}
        <div style={{
          width: '100%',
          background: 'rgba(0,0,0,0.5)', backdropFilter: 'blur(14px)',
          border: '1px solid rgba(255,255,255,0.08)',
          borderRadius: '14px', padding: '14px',
        }}>
          <div style={{ fontSize: '14px', fontFamily: 'DM Serif Display, serif', color: '#fff', marginBottom: '4px', lineHeight: 1.35, wordBreak: 'break-word' }}>
            {currentMovie.title}
          </div>
          <div style={{ fontSize: '11px', color: 'rgba(255,255,255,0.42)', marginBottom: '6px' }}>
            {currentMovie.year}{currentMovie.genres?.[0] ? ` · ${currentMovie.genres[0]}` : ''}
          </div>
          <div style={{ fontFamily: 'monospace', fontSize: '13px', color: 'var(--color-accent-amber)', marginBottom: '12px' }}>
            ★ {currentMovie.rating}
          </div>
          <button
            id={`player-goto-${currentMovie.tmdb_id}`}
            onClick={() => navigate(`/movies/${currentMovie.tmdb_id}`)}
            style={{
              width: '100%',
              display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px',
              padding: '8px 0',
              background: 'rgba(232,168,56,0.12)',
              border: '1px solid rgba(232,168,56,0.35)',
              borderRadius: '8px',
              color: 'var(--color-accent-amber)', fontSize: '12px',
              cursor: 'pointer', fontWeight: 600,
            }}
          >
            <ExternalLink size={13} /> Movie Page
          </button>
        </div>
      </div>

      {/* Progress bar */}
      <div style={{ position: 'absolute', bottom: 0, left: 0, right: 0, height: '3px', background: 'rgba(255,255,255,0.1)', zIndex: 20 }}>
        <div style={{ height: '100%', width: `${progress}%`, background: 'var(--color-accent-amber)', transition: 'width 0.3s' }} />
      </div>

      <style>{`@keyframes moodBob{0%,100%{transform:translateY(0)}50%{transform:translateY(5px)}}`}</style>
    </div>
  )
}

function ActionBtn({ id, icon, label, color, onClick, disabled }) {
  return (
    <div id={id} onClick={disabled ? undefined : onClick}
      style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '5px', cursor: disabled ? 'not-allowed' : 'pointer', opacity: disabled ? 0.35 : 1 }}
    >
      <div style={{ width: '52px', height: '52px', borderRadius: '50%', background: 'rgba(0,0,0,0.55)', backdropFilter: 'blur(12px)', border: '1px solid rgba(255,255,255,0.12)', display: 'flex', alignItems: 'center', justifyContent: 'center', color }}>
        {icon}
      </div>
      <span style={{ fontSize: '10px', fontWeight: 600, color: 'rgba(255,255,255,0.6)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
        {label}
      </span>
    </div>
  )
}
