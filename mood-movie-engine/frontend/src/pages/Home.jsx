import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Sparkles } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import client from '../api/client'
import Navbar from '../components/layout/Navbar'
import MovieCard from '../components/dashboard/MovieCard'
import MoodInputModal from '../components/mood/MoodInputModal'
import MoodPlayer from '../components/mood/MoodPlayer'

const MOOD_CHIPS = [
  { emoji: '😄', label: 'Joy', keyword: 'I feel amazing and full of energy today!' },
  { emoji: '😢', label: 'Sad', keyword: 'I feel really sad and down today.' },
  { emoji: '😤', label: 'Angry', keyword: 'I am so frustrated and angry right now.' },
  { emoji: '😱', label: 'Fear', keyword: 'I feel anxious and scared about everything.' },
  { emoji: '😌', label: 'Chill', keyword: 'I am relaxed and just want to chill out.' },
]

export default function Home() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [trending, setTrending] = useState([])
  const [loadingTrending, setLoadingTrending] = useState(true)
  const [showMoodModal, setShowMoodModal] = useState(false)
  const [moodResult, setMoodResult] = useState(null)  // from /mood/analyze
  const [showPlayer, setShowPlayer] = useState(false)
  const [prefillText, setPrefillText] = useState('')

  // Pick a random movie from the top 10 trending — different each page load
  const [featured, setFeatured] = useState(null)

  useEffect(() => {
    client.get('/movies/trending')
      .then(res => {
        const data = res.data || []
        setTrending(data)
        // Random pick from top 10 so hero changes every visit
        if (data.length > 0) {
          const pool = data.slice(0, Math.min(10, data.length))
          setFeatured(pool[Math.floor(Math.random() * pool.length)])
        }
      })
      .catch(() => setTrending([]))
      .finally(() => setLoadingTrending(false))
  }, [])

  const handleMoodResult = (result) => {
    setMoodResult(result)
    setShowMoodModal(false)
    setShowPlayer(true)
  }

  const handleMoodChip = (keyword) => {
    setPrefillText(keyword)
    setShowMoodModal(true)
  }

  return (
    <div className="page-enter" style={{ minHeight: '100vh', background: 'var(--color-bg-base)' }}>
      <Navbar onMoodClick={() => { setPrefillText(''); setShowMoodModal(true) }} />

      {/* Hero Section */}
      {featured && (
        <div className="hero">
          <img className="hero__backdrop" src={featured.backdrop_path || featured.poster_path} alt={featured.title} />
          <div className="hero__gradient" />
          <div className="hero__content">
            <p style={{ fontSize: '11px', letterSpacing: '0.15em', color: 'var(--color-accent-amber)', textTransform: 'uppercase', marginBottom: '12px' }}>
              ✦ Featured Tonight
            </p>
            <h2 className="font-serif" style={{ fontSize: '44px', lineHeight: 1.1, marginBottom: '12px' }}>
              {featured.title}
            </h2>
            <p style={{ color: 'var(--color-text-secondary)', fontSize: '14px', marginBottom: '8px' }}>
              {featured.year}{featured.genres?.[0] ? ` · ${featured.genres[0]}` : ''}
            </p>
            <p className="font-mono" style={{ color: 'var(--color-accent-amber)', fontSize: '16px', marginBottom: '16px' }}>
              ★ {featured.rating}
            </p>
            <p style={{ color: 'var(--color-text-secondary)', fontSize: '14px', maxWidth: '440px', marginBottom: '24px', lineHeight: 1.6 }}>
              {featured.overview?.slice(0, 180)}{featured.overview?.length > 180 ? '...' : ''}
            </p>
            <div style={{ display: 'flex', gap: '12px' }}>
              <button className="btn btn-primary" onClick={() => navigate(`/movies/${featured.tmdb_id}`)}>
                ▶ Watch Trailer
              </button>
            </div>
          </div>
        </div>
      )}

      <div className="container" style={{ paddingBottom: '80px' }}>
        {/* Trending Section */}
        <section style={{ marginBottom: '48px' }}>
          <div className="section-header">
            <h3 className="section-title">Trending This Week</h3>
          </div>
          {loadingTrending ? (
            <div style={{ display: 'flex', gap: '12px' }}>
              {[...Array(6)].map((_, i) => (
                <div key={i} className="skeleton" style={{ width: '160px', aspectRatio: '2/3', flex: '0 0 160px' }} />
              ))}
            </div>
          ) : (
            <div className="movie-row">
              {trending.map((movie, i) => (
                <MovieCard key={movie.tmdb_id} movie={movie} rank={i + 1}
                  onClick={() => navigate(`/movies/${movie.tmdb_id}`)} />
              ))}
            </div>
          )}
        </section>

        {/* Browse by Mood */}
        <section style={{ marginBottom: '48px' }}>
          <div className="section-header">
            <h3 className="section-title">Browse by Mood</h3>
          </div>
          <div className="mood-chips">
            {MOOD_CHIPS.map(chip => (
              <button
                key={chip.label}
                className="mood-chip"
                id={`mood-chip-${chip.label.toLowerCase()}`}
                onClick={() => handleMoodChip(chip.keyword)}
                style={{ background: 'var(--color-bg-surface)' }}
              >
                <span>{chip.emoji}</span>
                <span>{chip.label}</span>
              </button>
            ))}
          </div>
        </section>

        {/* Curated section placeholder */}
        <section>
          <div className="section-header">
            <h3 className="section-title">✦ Curated for You</h3>
          </div>
          <div style={{
            padding: '40px', textAlign: 'center',
            background: 'var(--color-bg-surface)', borderRadius: 'var(--radius-lg)',
            border: '1px dashed var(--color-bg-border)',
          }}>
            <p style={{ color: 'var(--color-text-muted)', fontSize: '14px', marginBottom: '16px' }}>
              🎭 Use Mood Matcher to get personalized recommendations powered by our graph database.
            </p>
            <button className="btn btn-outline" onClick={() => setShowMoodModal(true)}>
              <Sparkles size={16} /> Open Mood Matcher
            </button>
          </div>
        </section>
      </div>

      {/* Mood Input Modal */}
      {showMoodModal && (
        <MoodInputModal
          prefillText={prefillText}
          onClose={() => setShowMoodModal(false)}
          onResult={handleMoodResult}
        />
      )}

      {/* Mood Player */}
      {showPlayer && moodResult && (
        <MoodPlayer
          movies={moodResult.movies}
          emotion={moodResult.emotion}
          genreTags={moodResult.genre_tags}
          onClose={() => setShowPlayer(false)}
        />
      )}
    </div>
  )
}
