import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { ChevronLeft, Heart, Bookmark, Star } from 'lucide-react'
import client from '../api/client'

export default function MovieDetail() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [movie, setMovie] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [synopsisExpanded, setSynopsisExpanded] = useState(false)

  // Like / Watchlist state
  const [isLiked, setIsLiked] = useState(false)
  const [isWatchlisted, setIsWatchlisted] = useState(false)
  const [likeLoading, setLikeLoading] = useState(false)
  const [watchlistLoading, setWatchlistLoading] = useState(false)

  useEffect(() => {
    setLoading(true)
    client.get(`/movies/${id}`)
      .then(res => setMovie(res.data))
      .catch(() => setError('Movie not found.'))
      .finally(() => setLoading(false))
  }, [id])

  // Fetch current like/watchlist status once movie is loaded
  useEffect(() => {
    if (!id) return
    client.get(`/preferences/status/${id}`)
      .then(res => {
        setIsLiked(res.data.liked)
        setIsWatchlisted(res.data.watchlisted)
      })
      .catch(() => {}) // Not logged in — ignore
  }, [id])

  const handleLike = async () => {
    if (likeLoading) return
    setLikeLoading(true)
    try {
      const res = await client.post(`/preferences/like/${id}`)
      setIsLiked(res.data.status === 'added')
    } catch { }
    setLikeLoading(false)
  }

  const handleWatchlist = async () => {
    if (watchlistLoading) return
    setWatchlistLoading(true)
    try {
      const res = await client.post(`/preferences/watchlist/${id}`)
      setIsWatchlisted(res.data.status === 'added')
    } catch { }
    setWatchlistLoading(false)
  }

  if (loading) return (
    <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      <div className="spinner spinner-lg" />
    </div>
  )

  if (error || !movie) return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: '16px' }}>
      <p style={{ fontSize: '48px' }}>🎬</p>
      <h2 className="font-serif" style={{ fontSize: '24px' }}>Movie not found</h2>
      <button className="btn btn-outline" onClick={() => navigate('/home')}>Back to Dashboard</button>
    </div>
  )

  const fullStars = Math.floor(movie.rating / 2)
  const synopsis = movie.overview || ''

  return (
    <div className="page-enter" style={{ minHeight: '100vh', background: 'var(--color-bg-base)' }}>

      {/* Hero Backdrop */}
      <div style={{ position: 'relative', width: '100%', height: '400px', overflow: 'hidden' }}>
        {movie.backdrop_path && (
          <img src={movie.backdrop_path} alt={movie.title}
            style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'brightness(0.4)' }} />
        )}
        <div style={{ position: 'absolute', inset: 0, background: 'var(--color-gradient-hero)' }} />

        {/* Back button */}
        <button
          id="movie-detail-back"
          onClick={() => navigate(-1)}
          style={{
            position: 'absolute', top: '24px', left: '24px',
            display: 'flex', alignItems: 'center', gap: '6px',
            color: 'var(--color-text-primary)', fontSize: '14px',
            background: 'rgba(10,10,11,0.6)', padding: '8px 14px',
            borderRadius: 'var(--radius-full)', backdropFilter: 'blur(8px)',
            border: 'none', cursor: 'pointer',
          }}
        >
          <ChevronLeft size={16} /> Back
        </button>
      </div>

      <div className="container" style={{ paddingBottom: '80px' }}>

        {/* Poster + Info row */}
        <div style={{ display: 'flex', gap: '32px', marginTop: '-80px', position: 'relative', zIndex: 10, marginBottom: '40px', flexWrap: 'wrap' }}>
          {/* Poster */}
          {movie.poster_path && (
            <img src={movie.poster_path} alt={movie.title}
              style={{
                width: '160px', height: '240px', objectFit: 'cover',
                borderRadius: 'var(--radius-md)', boxShadow: 'var(--shadow-poster)',
                flexShrink: 0,
              }} />
          )}

          {/* Info */}
          <div style={{ flex: 1, paddingTop: '90px', minWidth: '240px' }}>
            <h1 className="font-serif" style={{ fontSize: '32px', marginBottom: '8px', lineHeight: 1.2 }}>
              {movie.title}
            </h1>
            <p style={{ color: 'var(--color-text-muted)', fontSize: '13px', marginBottom: '12px' }}>
              {movie.year}
              {movie.genres?.length > 0 && ` · ${movie.genres.join(' · ')}`}
              {movie.runtime && ` · ${movie.runtime}m`}
              {movie.director && ` · ${movie.director}`}
            </p>

            {/* Stars + Rating */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
              <div style={{ display: 'flex', gap: '2px' }}>
                {[1,2,3,4,5].map(n => (
                  <Star key={n} size={18}
                    fill={n <= fullStars ? 'var(--color-accent-amber)' : 'none'}
                    color={n <= fullStars ? 'var(--color-accent-amber)' : 'var(--color-bg-border)'}
                  />
                ))}
              </div>
              <span className="font-mono" style={{ fontSize: '18px', color: 'var(--color-accent-amber)' }}>
                {movie.rating}
              </span>
              <span style={{ color: 'var(--color-text-muted)', fontSize: '12px' }}>
                ({movie.vote_count?.toLocaleString()} ratings)
              </span>
            </div>

            {/* Action buttons — wired up with state + API calls */}
            <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
              <button
                id="detail-like-btn"
                className="btn btn-ghost"
                onClick={handleLike}
                disabled={likeLoading}
                style={{
                  height: '40px', fontSize: '13px',
                  color: isLiked ? '#e74c3c' : undefined,
                  borderColor: isLiked ? '#e74c3c' : undefined,
                  opacity: likeLoading ? 0.6 : 1,
                }}
              >
                <Heart size={15} fill={isLiked ? 'currentColor' : 'none'} />
                {isLiked ? 'Liked ✓' : 'Like'}
              </button>
              <button
                id="detail-watchlist-btn"
                className="btn btn-ghost"
                onClick={handleWatchlist}
                disabled={watchlistLoading}
                style={{
                  height: '40px', fontSize: '13px',
                  color: isWatchlisted ? 'var(--color-accent-amber)' : undefined,
                  borderColor: isWatchlisted ? 'var(--color-accent-amber)' : undefined,
                  opacity: watchlistLoading ? 0.6 : 1,
                }}
              >
                <Bookmark size={15} fill={isWatchlisted ? 'currentColor' : 'none'} />
                {isWatchlisted ? 'Saved ✓' : 'Watchlist'}
              </button>
            </div>
          </div>
        </div>

        <div className="divider" />

        {/* Synopsis */}
        <section style={{ marginBottom: '40px' }}>
          <h2 className="section-title" style={{ marginBottom: '16px' }}>Synopsis</h2>
          <p style={{ color: 'var(--color-text-secondary)', fontSize: '15px', lineHeight: 1.7 }}>
            {synopsisExpanded ? synopsis : synopsis.slice(0, 300) + (synopsis.length > 300 ? '...' : '')}
          </p>
          {synopsis.length > 300 && (
            <button onClick={() => setSynopsisExpanded(p => !p)}
              style={{ color: 'var(--color-accent-amber)', fontSize: '13px', marginTop: '8px', background: 'none', border: 'none', cursor: 'pointer' }}>
              {synopsisExpanded ? 'Show less' : 'Read more'}
            </button>
          )}
        </section>

        <div className="divider" />

        {/* Cast */}
        {movie.cast?.length > 0 && (
          <section style={{ marginBottom: '40px' }}>
            <h2 className="section-title" style={{ marginBottom: '20px' }}>Cast</h2>
            <div style={{ display: 'flex', gap: '20px', overflowX: 'auto', paddingBottom: '8px' }}>
              {movie.cast.map((member, i) => (
                <div key={i} style={{ flex: '0 0 72px', textAlign: 'center' }}>
                  {member.profile_path ? (
                    <img src={member.profile_path} alt={member.name}
                      style={{ width: '72px', height: '72px', borderRadius: '50%', objectFit: 'cover', border: '2px solid var(--color-bg-border)', marginBottom: '8px' }} />
                  ) : (
                    <div style={{
                      width: '72px', height: '72px', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center',
                      background: 'var(--color-bg-elevated)', border: '2px solid var(--color-bg-border)', marginBottom: '8px',
                      fontSize: '18px', color: 'var(--color-accent-amber)', fontFamily: 'DM Serif Display',
                    }}>
                      {member.name?.charAt(0)}
                    </div>
                  )}
                  <p style={{ fontSize: '11px', color: 'var(--color-text-primary)', lineHeight: 1.3 }}>{member.name}</p>
                  <p style={{ fontSize: '10px', color: 'var(--color-text-muted)', fontStyle: 'italic' }}>{member.character}</p>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Trailer */}
        {movie.trailer_url && (
          <>
            <div className="divider" />
            <section>
              <h2 className="section-title" style={{ marginBottom: '20px' }}>Trailer</h2>
              <div style={{ borderRadius: 'var(--radius-lg)', overflow: 'hidden', aspectRatio: '16/9' }}>
                <iframe src={movie.trailer_url} width="100%" height="100%" allow="autoplay; encrypted-media" allowFullScreen title="Trailer" style={{ border: 'none', display: 'block' }} />
              </div>
            </section>
          </>
        )}
      </div>
    </div>
  )
}
