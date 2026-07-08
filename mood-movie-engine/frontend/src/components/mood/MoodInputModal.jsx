import { useState, useEffect } from 'react'
import { X, Sparkles, CheckCircle } from 'lucide-react'
import client from '../../api/client'

const QUICK_MOODS = [
  { emoji: '😄', label: 'Joy',   text: 'I feel amazing and full of energy today!' },
  { emoji: '😢', label: 'Sad',   text: 'I feel really sad and down today.' },
  { emoji: '😤', label: 'Anger', text: 'I am so frustrated and angry right now.' },
  { emoji: '😱', label: 'Fear',  text: 'I feel anxious and scared about everything.' },
  { emoji: '😌', label: 'Chill', text: 'I just want to relax and unwind tonight.' },
]

const LOADING_STEPS = [
  'Reading emotional markers',
  'Mapping to cinema landscape',
  'Querying recommendation graph',
]

export default function MoodInputModal({ onClose, onResult, prefillText = '' }) {
  const [text, setText] = useState(prefillText)
  const [loading, setLoading] = useState(false)
  const [loadingStep, setLoadingStep] = useState(0)
  const [error, setError] = useState('')

  // Auto-submit if mood chip was clicked (prefillText set)
  useEffect(() => {
    if (prefillText) { setText(prefillText) }
  }, [prefillText])

  const handleSubmit = async (inputText) => {
    const finalText = (inputText || text).trim()
    if (!finalText) { setError('Please describe how you feel.'); return }
    setError('')
    setLoading(true)
    setLoadingStep(0)

    // Retrieve all tmdb_ids shown so far this session (across all mood calls)
    const SEEN_KEY = 'mood_seen_ids'
    const seenIds = JSON.parse(sessionStorage.getItem(SEEN_KEY) || '[]')

    // Stagger the loading steps visually
    const stepTimers = LOADING_STEPS.map((_, i) =>
      setTimeout(() => setLoadingStep(i + 1), (i + 1) * 900)
    )

    try {
      const res = await client.post(
        '/mood/analyze',
        { text: finalText, seen_ids: seenIds },
        { timeout: 90000 }
      )
      // Track all returned movie IDs as "seen" for future calls
      const newIds = (res.data.movies || []).map(m => m.tmdb_id).filter(Boolean)
      const updated = [...new Set([...seenIds, ...newIds])]
      // Cap at 150 so sessionStorage doesn't grow unbounded; drop oldest
      sessionStorage.setItem(SEEN_KEY, JSON.stringify(updated.slice(-150)))
      onResult(res.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Something went wrong. Please try again.')
      setLoading(false)
      stepTimers.forEach(t => clearTimeout(t))
    }
  }

  const charColor = text.length > 490 ? '#E74C3C' : text.length > 400 ? 'var(--color-accent-amber)' : 'var(--color-text-muted)'

  return (
    <div className="modal-backdrop" onClick={(e) => e.target === e.currentTarget && onClose()}>
      <div className="glass-card modal-content">

        {/* Loading State */}
        {loading ? (
          <div style={{ textAlign: 'center', padding: '20px 0' }}>
            {/* Waveform */}
            <div className="waveform" style={{ justifyContent: 'center', marginBottom: '32px' }}>
              {[...Array(8)].map((_, i) => (
                <div key={i} className="waveform__bar" style={{ height: `${20 + Math.random() * 20}px` }} />
              ))}
            </div>

            <h3 className="font-serif" style={{ fontSize: '22px', marginBottom: '28px' }}>
              Analyzing your mood...
            </h3>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', textAlign: 'left', maxWidth: '320px', margin: '0 auto' }}>
              {LOADING_STEPS.map((step, i) => (
                <div key={i} style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  {loadingStep > i
                    ? <CheckCircle size={18} color="var(--color-accent-green)" />
                    : <div style={{
                        width: '18px', height: '18px', borderRadius: '50%',
                        border: '2px solid var(--color-bg-border)',
                        ...(loadingStep === i && { borderTopColor: 'var(--color-accent-amber)', animation: 'spin 0.8s linear infinite' }),
                      }} />
                  }
                  <span style={{ color: loadingStep > i ? 'var(--color-text-primary)' : 'var(--color-text-muted)', fontSize: '14px' }}>
                    {step}
                  </span>
                </div>
              ))}
            </div>
            <style>{`@keyframes spin{to{transform:rotate(360deg)}}`}</style>
          </div>
        ) : (
          <>
            {/* Header */}
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '24px' }}>
              <h2 className="font-serif-i" style={{ fontSize: '26px', lineHeight: 1.2 }}>
                How are you feeling right now?
              </h2>
              <button id="mood-modal-close" onClick={onClose} style={{ color: 'var(--color-text-muted)', padding: '4px' }}>
                <X size={20} />
              </button>
            </div>

            {/* Textarea */}
            <div style={{ position: 'relative', marginBottom: '8px' }}>
              <textarea
                id="mood-text-input"
                className="form-textarea"
                placeholder="Type anything — what you just experienced, how your day went, how your mind feels..."
                value={text}
                onChange={e => setText(e.target.value.slice(0, 500))}
                maxLength={500}
                autoFocus
              />
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '20px' }}>
              <span className="form-error">{error}</span>
              <span className="font-mono" style={{ fontSize: '11px', color: charColor }}>{text.length} / 500</span>
            </div>

            {/* Quick mood chips */}
            <div style={{ marginBottom: '24px' }}>
              <p style={{ fontSize: '12px', color: 'var(--color-text-muted)', textAlign: 'center', marginBottom: '12px' }}>
                — or pick a mood —
              </p>
              <div style={{ display: 'flex', gap: '8px', justifyContent: 'center', flexWrap: 'wrap' }}>
                {QUICK_MOODS.map(m => (
                  <button
                    key={m.label}
                    id={`quick-mood-${m.label.toLowerCase()}`}
                    onClick={() => handleSubmit(m.text)}
                    style={{
                      background: 'var(--color-bg-elevated)', border: '1px solid var(--color-bg-border)',
                      borderRadius: 'var(--radius-full)', padding: '8px 14px',
                      fontSize: '13px', cursor: 'pointer', color: 'var(--color-text-secondary)',
                      display: 'flex', alignItems: 'center', gap: '6px',
                      transition: 'border-color 0.15s, color 0.15s',
                    }}
                    onMouseEnter={e => { e.currentTarget.style.borderColor = 'var(--color-accent-amber)'; e.currentTarget.style.color = 'var(--color-text-primary)' }}
                    onMouseLeave={e => { e.currentTarget.style.borderColor = 'var(--color-bg-border)'; e.currentTarget.style.color = 'var(--color-text-secondary)' }}
                  >
                    {m.emoji} {m.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Submit */}
            <button
              id="mood-submit-btn"
              className="btn btn-primary btn-lg btn-full"
              onClick={() => handleSubmit()}
              disabled={!text.trim()}
            >
              <Sparkles size={16} />
              Find My Vibe
            </button>
          </>
        )}
      </div>
    </div>
  )
}
