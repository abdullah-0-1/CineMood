import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Eye, EyeOff, ChevronLeft } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import client from '../api/client'

const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export default function Login() {
  const navigate = useNavigate()
  const { login } = useAuth()
  const [form, setForm] = useState({ email: '', password: '' })
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (!form.email || !form.password) { setError('Please fill in all fields.'); return }
    if (!EMAIL_REGEX.test(form.email)) { setError('Enter a valid email address.'); return }
    setLoading(true)
    try {
      const res = await client.post('/auth/login', form)
      const meRes = await client.get('/auth/me', {
        headers: { Authorization: `Bearer ${res.data.access_token}` }
      })
      login(meRes.data, res.data.access_token)
      navigate('/home')
    } catch (err) {
      setError(err.response?.data?.detail || 'Invalid email or password.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-layout page-enter">
      <div className="auth-layout__visual">
        <div style={{
          position: 'absolute', inset: 0,
          background: 'linear-gradient(135deg, #1A1A1E 0%, #0A0A0B 100%)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
        }}>
          <p className="font-serif-i" style={{ fontSize: '40px', color: 'var(--color-accent-amber)', opacity: 0.15, textAlign: 'center', padding: '40px' }}>
            The lights<br />are dimming.
          </p>
        </div>
      </div>

      <div className="auth-layout__form">
        <Link to="/" style={{ display: 'flex', alignItems: 'center', gap: '6px', color: 'var(--color-text-muted)', fontSize: '13px', marginBottom: '40px' }}>
          <ChevronLeft size={16} /> Back
        </Link>

        <div style={{ maxWidth: '380px' }}>
          <h2 className="font-serif-i" style={{ fontSize: '36px', marginBottom: '8px' }}>Welcome back.</h2>
          <p style={{ color: 'var(--color-text-secondary)', marginBottom: '36px' }}>The lights are dimming.</p>

          {error && (
            <div style={{
              background: 'rgba(192,57,43,0.1)', border: '1px solid rgba(192,57,43,0.3)',
              borderRadius: 'var(--radius-md)', padding: '12px 16px',
              color: '#E74C3C', fontSize: '14px', marginBottom: '20px',
              borderLeft: '3px solid #E74C3C',
            }}>{error}</div>
          )}

          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div className="form-group">
              <label className="form-label">Email Address</label>
              <input
                id="login-email"
                type="email"
                className="form-input"
                placeholder="you@email.com"
                value={form.email}
                onChange={e => setForm(p => ({ ...p, email: e.target.value }))}
              />
            </div>

            <div className="form-group">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <label className="form-label">Password</label>
              </div>
              <div style={{ position: 'relative' }}>
                <input
                  id="login-password"
                  type={showPassword ? 'text' : 'password'}
                  className="form-input"
                  placeholder="••••••••"
                  value={form.password}
                  onChange={e => setForm(p => ({ ...p, password: e.target.value }))}
                  style={{ paddingRight: '48px' }}
                />
                <button type="button" onClick={() => setShowPassword(p => !p)}
                  style={{ position: 'absolute', right: '14px', top: '50%', transform: 'translateY(-50%)', color: 'var(--color-text-muted)' }}>
                  {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>
            </div>

            <button
              id="login-submit"
              type="submit"
              className="btn btn-primary btn-lg btn-full"
              disabled={loading}
            >
              {loading
                ? <div style={{ display: 'flex', gap: '4px' }}>
                    {[0,1,2].map(i => (
                      <div key={i} style={{
                        width: '6px', height: '6px', borderRadius: '50%',
                        background: 'var(--color-text-inverse)',
                        animation: `bounce 1s ${i * 0.2}s infinite`,
                      }} />
                    ))}
                    <style>{`@keyframes bounce { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-4px)} }`}</style>
                  </div>
                : 'Sign In →'}
            </button>
          </form>

          <div style={{ margin: '24px 0', display: 'flex', alignItems: 'center', gap: '12px' }}>
            <div className="divider" style={{ flex: 1, margin: 0 }} />
            <span style={{ fontSize: '12px', color: 'var(--color-text-muted)' }}>or</span>
            <div className="divider" style={{ flex: 1, margin: 0 }} />
          </div>

          <p style={{ fontSize: '14px', color: 'var(--color-text-muted)', textAlign: 'center' }}>
            New here?{' '}
            <Link to="/register" style={{ color: 'var(--color-accent-amber)' }}>Create an account</Link>
          </p>
        </div>
      </div>
    </div>
  )
}
