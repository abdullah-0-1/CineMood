import { Link, useNavigate, useLocation } from 'react-router-dom'
import { Sparkles, User, Search } from 'lucide-react'
import { useAuth } from '../../context/AuthContext'
import { useState, useEffect } from 'react'
import SearchOverlay from '../search/SearchOverlay'

export default function Navbar({ onMoodClick }) {
  const { user, isAuthenticated } = useAuth()
  const navigate  = useNavigate()
  const location  = useLocation()
  const [scrolled, setScrolled]   = useState(false)
  const [showSearch, setShowSearch] = useState(false)

  useEffect(() => {
    const handler = () => setScrolled(window.scrollY > 80)
    window.addEventListener('scroll', handler)
    return () => window.removeEventListener('scroll', handler)
  }, [])

  // Global Cmd/Ctrl+K shortcut to open search
  useEffect(() => {
    const handler = (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault()
        setShowSearch(true)
      }
    }
    window.addEventListener('keydown', handler)
    return () => window.removeEventListener('keydown', handler)
  }, [])

  const isActive = (path) => location.pathname === path

  return (
    <>
      <nav className={`navbar${scrolled ? ' scrolled' : ''}`}>
        <Link to={isAuthenticated ? '/home' : '/'} className="navbar__logo">CINÉMOOD</Link>

        <div className="navbar__links">
          {isAuthenticated && (
            <Link to="/home" className={`navbar__link${isActive('/home') ? ' active' : ''}`}>
              Home
            </Link>
          )}

          <Link
            to="/discover"
            id="navbar-discover"
            className={`navbar__link${isActive('/discover') ? ' active' : ''}`}
          >
            Discover
          </Link>

          {/* Search icon button */}
          <button
            id="navbar-search"
            onClick={() => setShowSearch(true)}
            title="Search movies (Ctrl+K)"
            style={{
              background: 'var(--color-bg-surface)',
              border: '1px solid var(--color-bg-border)',
              borderRadius: '8px',
              padding: '6px 12px',
              display: 'flex', alignItems: 'center', gap: '6px',
              cursor: 'pointer',
              color: 'var(--color-text-muted)',
              fontSize: '12px',
              transition: 'border-color 0.2s, color 0.2s',
            }}
            onMouseEnter={e => {
              e.currentTarget.style.borderColor = 'var(--color-accent-amber)'
              e.currentTarget.style.color = 'var(--color-accent-amber)'
            }}
            onMouseLeave={e => {
              e.currentTarget.style.borderColor = 'var(--color-bg-border)'
              e.currentTarget.style.color = 'var(--color-text-muted)'
            }}
          >
            <Search size={14} />
            <span>Search</span>
            <kbd style={{
              background: 'var(--color-bg-elevated)',
              padding: '1px 5px', borderRadius: '4px',
              fontSize: '10px', letterSpacing: '0.02em',
            }}>⌘K</kbd>
          </button>

          {/* Mood Matcher button */}
          {isAuthenticated && (
            <button
              id="navbar-mood-btn"
              className="btn btn-primary btn-mood"
              style={{ height: '40px', fontSize: '13px' }}
              onClick={onMoodClick}
            >
              <Sparkles size={15} />
              Mood Matcher
            </button>
          )}

          {/* Profile icon + username */}
          {isAuthenticated && (
            <button
              id="navbar-profile"
              onClick={() => navigate('/profile')}
              style={{
                display: 'flex', alignItems: 'center', gap: '6px',
                color: isActive('/profile') ? 'var(--color-accent-amber)' : 'var(--color-text-muted)',
                fontSize: '13px',
                background: 'none', border: 'none', cursor: 'pointer',
                transition: 'color 0.2s',
              }}
              title="Profile"
            >
              <User size={16} />
              <span>{user?.username}</span>
            </button>
          )}

          {!isAuthenticated && (
            <Link to="/login" className="btn btn-primary" style={{ height: '36px', fontSize: '13px' }}>
              Sign In
            </Link>
          )}
        </div>
      </nav>

      {/* Search overlay — rendered at navbar level so it's above everything */}
      {showSearch && <SearchOverlay onClose={() => setShowSearch(false)} />}
    </>
  )
}
