import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Eye, EyeOff, ChevronLeft } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import client from '../api/client'

const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export default function Register() {
  const navigate = useNavigate()
  const { login } = useAuth()
  const [form, setForm] = useState({ username: '', email: '', password: '' })
  const [errors, setErrors] = useState({})
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [apiError, setApiError] = useState('')

  const passwordStrength = (p) => {
    if (!p) return 0
    if (p.length < 8) return 1

    let score = 2 // Fair baseline at 8+ characters
    if (p.length >= 10) score = 3
    if (/[A-Z]/.test(p) && /[0-9]/.test(p) && /[^a-zA-Z0-9]/.test(p)) score = 4
    return score
  }
  const strength = passwordStrength(form.password)

  const validate = () => {
    const e = {}
    if (form.username.trim().length < 3) e.username = 'At least 3 characters required.'
    if (!EMAIL_REGEX.test(form.email)) e.email = 'Enter a valid email address.'
    if (form.password.length < 8) e.password = 'At least 8 characters required.'
    setErrors(e)
    return Object.keys(e).length === 0
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setApiError('')
    if (!validate()) return
    setLoading(true)
    try {
      await client.post('/auth/register', form)
      // Auto-login after registration
      const res = await client.post('/auth/login', { email: form.email, password: form.password })
      const meRes = await client.get('/auth/me', {
        headers: { Authorization: `Bearer ${res.data.access_token}` }
      })
      login(meRes.data, res.data.access_token)
      navigate('/home')
    } catch (err) {
      setApiError(err.response?.data?.detail || 'Registration failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const strengthLabels = ['', 'Weak', 'Fair', 'Good', 'Strong']
  const strengthColors = ['', '#E74C3C', '#E67E22', 'var(--color-accent-amber)', 'var(--color-accent-green)']

  return (
    <div className="auth-layout page-enter">
      {/* Left visual panel */}
      <div className="auth-layout__visual">
        <div style={{
          position: 'absolute', inset: 0,
          background: 'linear-gradient(135deg, #1A1A1E 0%, #0A0A0B 100%)',
          display: 'flex', alignItems: 'center', justifyContent: 'center',
        }}>
          <p className="font-serif" style={{ fontSize: '48px', color: 'var(--color-accent-amber)', opacity: 0.15, textAlign: 'center', padding: '40px' }}>
            Your taste.<br />Your mood.<br />Your cinema.
          </p>
        </div>
      </div>

      {/* Right form panel */}
      <div className="auth-layout__form">
        <Link to="/" style={{ display: 'flex', alignItems: 'center', gap: '6px', color: 'var(--color-text-muted)', fontSize: '13px', marginBottom: '40px' }}>
          <ChevronLeft size={16} /> Back
        </Link>

        <div style={{ maxWidth: '380px' }}>
          <h2 className="font-serif" style={{ fontSize: '32px', marginBottom: '8px' }}>Create your account</h2>
          <p style={{ color: 'var(--color-text-secondary)', marginBottom: '36px' }}>Your taste. Your mood. Your cinema.</p>

          {apiError && (
            <div style={{
              background: 'rgba(192,57,43,0.1)', border: '1px solid rgba(192,57,43,0.3)',
              borderRadius: 'var(--radius-md)', padding: '12px 16px',
              color: '#E74C3C', fontSize: '14px', marginBottom: '20px',
            }}>{apiError}</div>
          )}

          <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div className="form-group">
              <label className="form-label">Username</label>
              <input
                id="register-username"
                className={`form-input${errors.username ? ' error' : ''}`}
                placeholder="@username"
                value={form.username}
                onChange={e => setForm(p => ({ ...p, username: e.target.value }))}
              />
              {errors.username && <span className="form-error">{errors.username}</span>}
            </div>

            <div className="form-group">
              <label className="form-label">Email Address</label>
              <input
                id="register-email"
                type="email"
                className={`form-input${errors.email ? ' error' : ''}`}
                placeholder="you@email.com"
                value={form.email}
                onChange={e => setForm(p => ({ ...p, email: e.target.value }))}
              />
              {errors.email && <span className="form-error">{errors.email}</span>}
            </div>

            <div className="form-group">
              <label className="form-label">Password</label>
              <div style={{ position: 'relative' }}>
                <input
                  id="register-password"
                  type={showPassword ? 'text' : 'password'}
                  className={`form-input${errors.password ? ' error' : ''}`}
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
              {form.password && (
                <>
                  <div className="password-strength">
                    {[1,2,3,4].map(n => (
                      <div key={n} className={`password-strength__seg${strength >= n ? ` lit-${n}` : ''}`} />
                    ))}
                  </div>
                  <span style={{ fontSize: '11px', color: strengthColors[strength] }}>
                    {strengthLabels[strength]}
                  </span>
                </>
              )}
              {form.password && form.password.length < 8 && (
                <span className="form-error">At least 8 characters required.</span>
              )}
              {errors.password && <span className="form-error">{errors.password}</span>}
            </div>

            <button
              id="register-submit"
              type="submit"
              className="btn btn-primary btn-lg btn-full"
              disabled={loading}
            >
              {loading ? <div className="spinner" style={{ width: '20px', height: '20px' }} /> : 'Create Account →'}
            </button>
          </form>

          <p style={{ marginTop: '24px', fontSize: '14px', color: 'var(--color-text-muted)', textAlign: 'center' }}>
            Already have an account?{' '}
            <Link to="/login" style={{ color: 'var(--color-accent-amber)' }}>Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  )
}
