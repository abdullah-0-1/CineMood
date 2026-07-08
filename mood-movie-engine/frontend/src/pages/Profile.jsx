/**
 * Profile Page — User dashboard with likes, watchlist, and graph recommendations.
 * Shows personalized data from PostgreSQL preferences + Neo4j graph traversal.
 */
import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Heart, Bookmark, Sparkles, Film, LogOut, Trash2 } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import client from '../api/client'
import Navbar from '../components/layout/Navbar'
import MovieCard from '../components/dashboard/MovieCard'
import MoodInputModal from '../components/mood/MoodInputModal'

const TAB_LIKES      = 'likes'
const TAB_WATCHLIST  = 'watchlist'
const TAB_RECS       = 'recommendations'

export default function Profile() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const [profile, setProfile]             = useState(null)
  const [prefs, setPrefs]                 = useState(null)
  const [recs, setRecs]                   = useState(null)
  const [activeTab, setActiveTab]         = useState(TAB_LIKES)
  const [loading, setLoading]             = useState(true)
  const [recsLoading, setRecsLoading]     = useState(false)
  const [clearing, setClearing]           = useState(false)
  const [showMoodModal, setShowMoodModal] = useState(false)

  useEffect(() => {
    // Fetch profile stats and preferences in parallel
    Promise.all([
      client.get('/auth/me'),
      client.get('/preferences/'),
    ])
      .then(([meRes, prefsRes]) => {
        setProfile(meRes.data)
        setPrefs(prefsRes.data)
      })
      .catch(() => {})
      .finally(() => setLoading(false))

    // Backfill Neo4j on every profile load — idempotent, fires in background
    client.post('/preferences/backfill-graph').catch(() => {})
  }, [])

  const loadRecs = () => {
    setRecsLoading(true)
    setRecs(null)
    client.get('/preferences/recommendations')
      .then(res => setRecs(res.data))
      .catch(() => setRecs({ movies: [], reasons: {}, message: 'Could not load recommendations.' }))
      .finally(() => setRecsLoading(false))
  }

  const handleTabChange = (tab) => {
    setActiveTab(tab)
    if (tab === TAB_RECS) loadRecs()
  }

  const handleClear = async () => {
    if (clearing) return
    const label = activeTab === TAB_LIKES ? 'likes' : 'watchlist'
    if (!window.confirm(`Clear all ${label}? This cannot be undone.`)) return
    setClearing(true)
    try {
      await client.delete(`/preferences/clear/${label}`)
      // Refresh preferences after clear
      const res = await client.get('/preferences/')
      setPrefs(res.data)
      const meRes = await client.get('/auth/me')
      setProfile(meRes.data)
    } catch {}
    setClearing(false)
  }

  const handleLogout = () => { logout(); navigate('/') }

  const tabs = [
    { id: TAB_LIKES,     icon: Heart,    label: 'Liked',           count: prefs?.counts?.likes },
    { id: TAB_WATCHLIST, icon: Bookmark, label: 'Watchlist',       count: prefs?.counts?.watchlist },
    { id: TAB_RECS,      icon: Sparkles, label: 'For You (Graph)', count: null },
  ]

  const currentMovies = activeTab === TAB_LIKES
    ? (prefs?.likes || [])
    : activeTab === TAB_WATCHLIST
    ? (prefs?.watchlist || [])
    : (recs?.movies || [])

  return (
    <div className="page-enter" style={{ minHeight: '100vh', background: 'var(--color-bg-base)' }}>
      <Navbar onMoodClick={() => setShowMoodModal(true)} />

      <div className="container" style={{ paddingTop: '100px', paddingBottom: '80px' }}>

        {/* Profile Header Card */}
        <div style={{
          background: 'var(--color-bg-surface)',
          border: '1px solid var(--color-bg-border)',
          borderRadius: 'var(--radius-lg)',
          padding: '32px',
          marginBottom: '32px',
          display: 'flex',
          alignItems: 'center',
          gap: '24px',
          flexWrap: 'wrap',
        }}>
          {/* Avatar */}
          <div style={{
            width: '72px', height: '72px', borderRadius: '50%',
            background: 'linear-gradient(135deg, var(--color-accent-amber), var(--color-accent-purple))',
            display: 'flex', alignItems: 'center', justifyContent: 'center',
            fontSize: '28px', fontWeight: 700, color: '#000', flexShrink: 0,
          }}>
            {(profile?.username || user?.username || '?')[0].toUpperCase()}
          </div>

          {/* Info */}
          <div style={{ flex: 1 }}>
            <h1 className="font-serif" style={{ fontSize: '28px', marginBottom: '4px' }}>
              {profile?.username || user?.username}
            </h1>
            <p style={{ color: 'var(--color-text-muted)', fontSize: '13px', marginBottom: '12px' }}>
              {profile?.email}
              {profile?.created_at && (
                <span> · Member since {new Date(profile.created_at).toLocaleDateString('en-US', { month: 'long', year: 'numeric' })}</span>
              )}
            </p>
            {/* Stats row */}
            <div style={{ display: 'flex', gap: '24px', flexWrap: 'wrap' }}>
              {[
                { icon: Heart,    label: 'Liked',       val: profile?.likes_count ?? '—' },
                { icon: Bookmark, label: 'Watchlist',   val: profile?.watchlist_count ?? '—' },
                { icon: Film,     label: 'Mood Sessions', val: profile?.sessions_count ?? '—' },
              ].map(({ icon: Icon, label, val }) => (
                <div key={label} style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <Icon size={14} color="var(--color-accent-amber)" />
                  <span className="font-mono" style={{ fontSize: '16px', fontWeight: 600 }}>{val}</span>
                  <span style={{ fontSize: '12px', color: 'var(--color-text-muted)' }}>{label}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Logout */}
          <button
            id="profile-logout"
            onClick={handleLogout}
            style={{
              display: 'flex', alignItems: 'center', gap: '6px',
              color: 'var(--color-text-muted)', fontSize: '13px',
              background: 'none', border: 'none', cursor: 'pointer',
            }}
          >
            <LogOut size={15} /> Logout
          </button>
        </div>

        {/* Tab Bar + Clear button */}
        <div style={{ display: 'flex', alignItems: 'center', marginBottom: '24px', borderBottom: '1px solid var(--color-bg-border)' }}>
          <div style={{ display: 'flex', gap: '4px', flex: 1 }}>
            {tabs.map(({ id, icon: Icon, label, count }) => (
              <button
                key={id}
                id={`profile-tab-${id}`}
                onClick={() => handleTabChange(id)}
                style={{
                  display: 'flex', alignItems: 'center', gap: '6px',
                  padding: '10px 18px',
                  fontSize: '13px', fontWeight: 500,
                  cursor: 'pointer',
                  background: 'none',
                  border: 'none',
                  borderBottom: activeTab === id
                    ? '2px solid var(--color-accent-amber)'
                    : '2px solid transparent',
                  color: activeTab === id
                    ? 'var(--color-accent-amber)'
                    : 'var(--color-text-secondary)',
                  transition: 'all 0.2s',
                  marginBottom: '-1px',
                }}
              >
                <Icon size={14} />
                {label}
                {count != null && (
                  <span style={{
                    background: 'var(--color-bg-border)',
                    borderRadius: '10px',
                    padding: '1px 7px',
                    fontSize: '11px',
                    color: 'var(--color-text-muted)',
                  }}>
                    {count}
                  </span>
                )}
              </button>
            ))}
          </div>

          {/* Clear button — only visible on Likes/Watchlist tabs with items */}
          {(activeTab === TAB_LIKES || activeTab === TAB_WATCHLIST) &&
           (activeTab === TAB_LIKES ? prefs?.likes?.length : prefs?.watchlist?.length) > 0 && (
            <button
              id={`profile-clear-${activeTab}`}
              onClick={handleClear}
              disabled={clearing}
              style={{
                display: 'flex', alignItems: 'center', gap: '5px',
                padding: '6px 12px',
                fontSize: '12px',
                color: 'var(--color-accent-red)',
                background: 'rgba(239,68,68,0.08)',
                border: '1px solid rgba(239,68,68,0.3)',
                borderRadius: '6px',
                cursor: clearing ? 'not-allowed' : 'pointer',
                opacity: clearing ? 0.6 : 1,
                transition: 'all 0.2s',
                marginBottom: '8px',
              }}
            >
              <Trash2 size={13} />
              {clearing ? 'Clearing…' : `Clear ${activeTab === TAB_LIKES ? 'Likes' : 'Watchlist'}`}
            </button>
          )}
        </div>

        {/* Tab Content */}
        {loading ? (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(160px, 1fr))', gap: '16px' }}>
            {[...Array(8)].map((_, i) => (
              <div key={i} className="skeleton" style={{ aspectRatio: '2/3', borderRadius: '12px' }} />
            ))}
          </div>
        ) : activeTab === TAB_RECS && recsLoading ? (
          <div style={{ textAlign: 'center', padding: '60px', color: 'var(--color-text-muted)' }}>
            <Sparkles size={32} style={{ marginBottom: '12px', opacity: 0.5 }} />
            <p>Traversing the graph...</p>
          </div>
        ) : currentMovies.length === 0 ? (
          <div style={{
            textAlign: 'center', padding: '60px',
            background: 'var(--color-bg-surface)',
            borderRadius: 'var(--radius-lg)',
            border: '1px dashed var(--color-bg-border)',
          }}>
            {activeTab === TAB_RECS ? (
              <>
                <Sparkles size={40} style={{ marginBottom: '16px', color: 'var(--color-accent-amber)' }} />
                <p style={{ color: 'var(--color-text-secondary)', marginBottom: '12px' }}>
                  {recs?.message || 'Like some movies first to get personalized graph recommendations!'}
                </p>
                <p style={{ fontSize: '12px', color: 'var(--color-text-muted)' }}>
                  Our Neo4j graph finds movies sharing actors/directors with your liked movies.
                </p>
              </>
            ) : (
              <>
                {activeTab === TAB_LIKES ? <Heart size={40} style={{ marginBottom: '16px', color: 'var(--color-accent-red)', opacity: 0.5 }} /> : <Bookmark size={40} style={{ marginBottom: '16px', opacity: 0.5 }} />}
                <p style={{ color: 'var(--color-text-muted)', marginBottom: '16px' }}>
                  {activeTab === TAB_LIKES ? 'No liked movies yet.' : 'Your watchlist is empty.'}
                </p>
                <button className="btn btn-primary" onClick={() => setShowMoodModal(true)}>
                  <Sparkles size={15} /> Find Movies
                </button>
              </>
            )}
          </div>
        ) : (
          <>
            {/* Refresh button — visible on recs tab */}
            {activeTab === TAB_RECS && (
              <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: '12px' }}>
                <button
                  id="profile-recs-refresh"
                  onClick={loadRecs}
                  style={{
                    display: 'flex', alignItems: 'center', gap: '6px',
                    padding: '6px 14px', fontSize: '12px',
                    color: 'var(--color-accent-amber)',
                    background: 'rgba(251,191,36,0.08)',
                    border: '1px solid rgba(251,191,36,0.3)',
                    borderRadius: '6px', cursor: 'pointer',
                    transition: 'all 0.2s',
                  }}
                  onMouseEnter={e => e.currentTarget.style.background = 'rgba(251,191,36,0.15)'}
                  onMouseLeave={e => e.currentTarget.style.background = 'rgba(251,191,36,0.08)'}
                >
                  <Sparkles size={12} /> Refresh Recommendations
                </button>
              </div>
            )}
            <div className="movie-row" style={{ flexWrap: 'wrap' }}>
              {currentMovies.map((movie, i) => (
                <MovieCard
                  key={movie.tmdb_id}
                  movie={movie}
                  rank={i + 1}
                  onClick={() => navigate(`/movies/${movie.tmdb_id}`)}
                  reason={
                    activeTab === TAB_RECS && recs?.reasons
                      ? recs.reasons[String(movie.tmdb_id)]
                      : undefined
                  }
                />
              ))}
            </div>
          </>
        )}
      </div>

      {showMoodModal && (
        <MoodInputModal
          prefillText=""
          onClose={() => setShowMoodModal(false)}
          onResult={() => setShowMoodModal(false)}
        />
      )}
    </div>
  )
}
