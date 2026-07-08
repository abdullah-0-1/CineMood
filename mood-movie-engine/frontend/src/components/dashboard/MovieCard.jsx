/**
 * MovieCard — Poster card used in trending rows and profile grids.
 * Reads liked/watchlisted state from PreferencesContext so the heart/bookmark
 * icon is always correct across Home, MoodPlayer, and Profile.
 */
import { usePreferences } from '../../context/PreferencesContext'
import { Heart, Bookmark } from 'lucide-react'

export default function MovieCard({ movie, rank, onClick, reason }) {
  const { likedIds, watchlistIds, toggleLike, toggleWatchlist } = usePreferences()
  const tmdbId = Number(movie.tmdb_id)

  const liked       = likedIds.has(tmdbId)
  const watchlisted = watchlistIds.has(tmdbId)

  const posterSrc = movie.poster_path
    || `https://via.placeholder.com/160x240/111113/5C5752?text=${encodeURIComponent(movie.title)}`

  const handleLike = (e) => {
    e.stopPropagation()
    toggleLike(tmdbId)
  }

  const handleWatchlist = (e) => {
    e.stopPropagation()
    toggleWatchlist(tmdbId)
  }

  return (
    <div
      className="movie-card"
      onClick={onClick}
      id={`movie-card-${tmdbId}`}
    >
      <img className="movie-card__poster" src={posterSrc} alt={movie.title} loading="lazy" />
      {rank && <span className="movie-card__rank">{String(rank).padStart(2, '0')}</span>}

      {/* Hover overlay with wired action buttons */}
      <div className="movie-card__overlay">
        {/* Like button */}
        <button
          id={`card-like-${tmdbId}`}
          onClick={handleLike}
          title={liked ? 'Unlike' : 'Like'}
          style={{
            background: 'none', border: 'none', cursor: 'pointer', padding: '4px',
            color: liked ? '#e74c3c' : 'white',
            transition: 'color 0.2s, transform 0.15s',
            transform: liked ? 'scale(1.2)' : 'scale(1)',
          }}
        >
          <Heart size={20} fill={liked ? 'currentColor' : 'none'} />
        </button>

        {/* Watchlist button */}
        <button
          id={`card-watchlist-${tmdbId}`}
          onClick={handleWatchlist}
          title={watchlisted ? 'Remove from list' : 'Add to list'}
          style={{
            background: 'none', border: 'none', cursor: 'pointer', padding: '4px',
            color: watchlisted ? 'var(--color-accent-amber)' : 'white',
            transition: 'color 0.2s, transform 0.15s',
            transform: watchlisted ? 'scale(1.2)' : 'scale(1)',
          }}
        >
          <Bookmark size={20} fill={watchlisted ? 'currentColor' : 'none'} />
        </button>
      </div>

      <div className="movie-card__info">
        <p className="movie-card__title">{movie.title}</p>
        <p className="movie-card__rating">★ {movie.rating}</p>
        {reason && (
          <p style={{
            fontSize: '10px',
            color: 'var(--color-accent-amber)',
            lineHeight: 1.3,
            marginTop: '3px',
            whiteSpace: 'normal',
          }}>
            ✦ {reason}
          </p>
        )}
      </div>
    </div>
  )
}
