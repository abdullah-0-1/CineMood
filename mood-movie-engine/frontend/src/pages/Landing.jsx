import { Link } from 'react-router-dom'
import { Sparkles } from 'lucide-react'

const BG_IMAGES = [
  'https://image.tmdb.org/t/p/original/aCIFiOnfbEBxmjfqs3jDIgpLKNh.jpg',
  'https://image.tmdb.org/t/p/original/qs9MCy8EAWNJyMxpkPmKEjQ3BFm.jpg',
  'https://image.tmdb.org/t/p/original/xJWPZIYOEFIjZpBL7SVBGnzRLeV.jpg',
]

const MARQUEE_TITLES = 'THE GODFATHER · BLADE RUNNER · IN THE MOOD FOR LOVE · MULHOLLAND DRIVE · 2001 A SPACE ODYSSEY · SPIRITED AWAY · PARASITE · THERE WILL BE BLOOD · MAGNOLIA · THE TREE OF LIFE · ETERNAL SUNSHINE · EYES WIDE SHUT · VERTIGO · CHINATOWN · APOCALYPSE NOW ·'

export default function Landing() {
  return (
    <div className="landing" style={{ position: 'relative', minHeight: '100vh', overflow: 'hidden' }}>
      {/* Background with Ken Burns */}
      <div style={{
        position: 'absolute', inset: 0, overflow: 'hidden',
        background: `url(${BG_IMAGES[0]}) center/cover no-repeat`,
        filter: 'brightness(0.35) blur(3px)',
        transform: 'scale(1.05)',
        animation: 'kenburns 15s ease-in-out infinite alternate',
      }} />
      <style>{`
        @keyframes kenburns {
          from { transform: scale(1.05) translate(0,0); }
          to   { transform: scale(1.12) translate(-1%,-1%); }
        }
        @keyframes marquee {
          from { transform: translateX(0); }
          to   { transform: translateX(-50%); }
        }
        .marquee-track { animation: marquee 40s linear infinite; }
        .marquee-track:hover { animation-play-state: paused; }
      `}</style>

      {/* Vignette */}
      <div style={{
        position: 'absolute', inset: 0,
        background: 'radial-gradient(ellipse at center, transparent 30%, rgba(10,10,11,0.85) 100%)',
      }} />

      {/* Center card */}
      <div style={{
        position: 'relative', zIndex: 10,
        minHeight: '100vh', display: 'flex', flexDirection: 'column',
        alignItems: 'center', justifyContent: 'center', padding: '24px',
      }}>
        <div className="glass-card page-enter" style={{
          padding: '48px 40px', width: '100%', maxWidth: '420px',
          animationDelay: '300ms',
        }}>
          {/* Logo */}
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
            <span style={{ fontSize: '28px' }}>🎬</span>
            <h1 className="font-serif" style={{ fontSize: '38px', color: 'var(--color-accent-amber)', letterSpacing: '-0.02em' }}>
              CINÉMOOD
            </h1>
          </div>
          <p style={{ color: 'var(--color-text-secondary)', fontSize: '15px', marginBottom: '36px', lineHeight: 1.5 }}>
            Discover films that feel like exactly what you need right now.
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <Link to="/register">
              <button className="btn btn-primary btn-lg btn-full" id="landing-create-account">
                <Sparkles size={16} />
                Create Account
              </button>
            </Link>
            <Link to="/login">
              <button className="btn btn-outline btn-lg btn-full" id="landing-sign-in">
                Sign In
              </button>
            </Link>
          </div>

          <div className="divider" />
          <p style={{ fontSize: '13px', color: 'var(--color-text-muted)', fontStyle: 'italic', lineHeight: 1.5, textAlign: 'center' }}>
            "Cinema is a mirror by which we often see ourselves."<br />
            <span style={{ opacity: 0.7 }}>— Wim Wenders</span>
          </p>
        </div>
      </div>

      {/* Marquee footer */}
      <div style={{
        position: 'absolute', bottom: '20px', left: 0, right: 0,
        overflow: 'hidden', zIndex: 10,
      }}>
        <div className="marquee-track" style={{
          display: 'flex', whiteSpace: 'nowrap', width: 'max-content',
        }}>
          {[MARQUEE_TITLES, MARQUEE_TITLES].map((t, i) => (
            <span key={i} style={{
              fontSize: '11px', letterSpacing: '0.2em', color: 'var(--color-text-primary)',
              opacity: 0.15, fontFamily: 'DM Sans', textTransform: 'uppercase',
              paddingRight: '40px',
            }}>{t}</span>
          ))}
        </div>
      </div>
    </div>
  )
}
