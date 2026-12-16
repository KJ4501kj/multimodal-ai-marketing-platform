import { useEffect, useMemo, useRef, useState } from 'react';
import {
  Sparkles, Mail, Lock, User, Eye, EyeOff, ArrowRight,
  Megaphone, Send, Hash, Lightbulb, TrendingUp, ShieldCheck, Zap, Check,
} from 'lucide-react';
import './AuthPage.css';

const ACCENTS = ['#7c3aed', '#2563eb', '#f97316', '#facc15', '#ec4899'];

function AuthPage({ onAuth }) {
  const [mode, setMode] = useState('login'); // 'login' | 'signup'
  const [showPw, setShowPw] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [celebrating, setCelebrating] = useState(false);
  const [form, setForm] = useState({ name: '', email: '', password: '' });

  const leftPupil = useRef(null);
  const rightPupil = useRef(null);
  const sceneRef = useRef(null);

  const isSignup = mode === 'signup';

  // Eyes follow the cursor + subtle parallax on the scene.
  useEffect(() => {
    function move(e) {
      [leftPupil.current, rightPupil.current].forEach((eye) => {
        if (!eye) return;
        const r = eye.parentElement.getBoundingClientRect();
        const cx = r.left + r.width / 2;
        const cy = r.top + r.height / 2;
        const angle = Math.atan2(e.clientY - cy, e.clientX - cx);
        const dist = Math.min(7, Math.hypot(e.clientX - cx, e.clientY - cy) / 22);
        eye.style.transform = `translate(${Math.cos(angle) * dist}px, ${Math.sin(angle) * dist}px)`;
      });
      if (sceneRef.current) {
        const px = (e.clientX / window.innerWidth - 0.5) * 14;
        const py = (e.clientY / window.innerHeight - 0.5) * 14;
        sceneRef.current.style.transform = `translate(${px}px, ${py}px)`;
      }
    }
    window.addEventListener('mousemove', move);
    return () => window.removeEventListener('mousemove', move);
  }, []);

  const confetti = useMemo(
    () =>
      Array.from({ length: 18 }).map((_, i) => ({
        cx: `${(Math.random() - 0.5) * 360}px`,
        cy: `${-120 - Math.random() * 160}px`,
        cr: `${(Math.random() - 0.5) * 720}deg`,
        color: ACCENTS[i % ACCENTS.length],
        delay: `${Math.random() * 0.15}s`,
        left: `${42 + Math.random() * 16}%`,
      })),
    [],
  );

  function update(key) {
    return (e) => setForm((f) => ({ ...f, [key]: e.target.value }));
  }

  function handleSubmit(e) {
    e.preventDefault();
    if (submitting) return;
    setSubmitting(true);
    setCelebrating(true);
    // Let the mascot celebrate, then enter the app.
    window.setTimeout(() => {
      onAuth?.({ mode, ...form });
    }, 1400);
  }

  function switchMode(next) {
    if (next === mode) return;
    setMode(next);
    setCelebrating(false);
  }

  return (
    <div className={`auth-page${celebrating ? ' is-celebrating' : ''}`}>
      {/* ===================== LEFT: illustration ===================== */}
      <section className="ap-stage">
        <span className="ap-blob b1" />
        <span className="ap-blob b2" />
        <span className="ap-blob b3" />
        <div className="ap-grid" />

        {/* neural network lines */}
        <svg className="ap-neural" viewBox="0 0 600 600" preserveAspectRatio="none" aria-hidden="true">
          {[
            [80, 120, 300, 300], [300, 300, 520, 140], [300, 300, 120, 470],
            [300, 300, 500, 470], [80, 120, 120, 470], [520, 140, 500, 470],
          ].map(([x1, y1, x2, y2], i) => (
            <line key={i} className="ap-link" x1={x1} y1={y1} x2={x2} y2={y2}
              stroke="rgba(124,58,237,0.28)" strokeWidth="1.5" />
          ))}
          {[[80, 120], [520, 140], [120, 470], [500, 470], [300, 300]].map(([cx, cy], i) => (
            <circle key={`n${i}`} className="ap-node" cx={cx} cy={cy} r={i === 4 ? 8 : 5}
              fill={ACCENTS[i % ACCENTS.length]} />
          ))}
        </svg>

        <header className="ap-stage-head">
          <div className="ap-brand">
            <span className="ap-brand-mark"><Sparkles size={22} /></span>
            <span>
              <span className="ap-brand-name" style={{ display: 'block' }}>AI Marketing Studio</span>
              <span className="ap-brand-sub">Your AI marketing workspace</span>
            </span>
          </div>
          <h1 className="ap-stage-tag">
            Create campaigns faster <span className="ap-grad">with AI.</span>
          </h1>
          <p className="ap-stage-copy">
            Generate high-converting ads, emails, social posts, and campaign ideas in seconds.
          </p>
        </header>

        {/* the animated scene */}
        <div className="ap-scene">
          <div className="ap-scene-inner" ref={sceneRef}>
            {/* floating marketing cards */}
            <div className="ap-card c-idea">
              <div className="ap-card-label"><span className="ap-dot is-orange"><Lightbulb size={13} /></span>Campaign idea</div>
              <div className="ap-card-body">Summer launch: “Glow all season”</div>
            </div>
            <div className="ap-card c-ad">
              <div className="ap-card-label"><span className="ap-dot is-purple"><Megaphone size={13} /></span>Ad copy</div>
              <div className="ap-card-body">Convert 2x more clicks today →</div>
            </div>
            <div className="ap-card c-email">
              <div className="ap-card-label"><span className="ap-dot is-blue"><Send size={13} /></span>Subject line</div>
              <div className="ap-card-body">Your cart misses you 🛒</div>
            </div>
            <div className="ap-card c-social">
              <div className="ap-card-label"><span className="ap-dot is-pink"><Hash size={13} /></span>Social post</div>
              <div className="ap-card-body">3 hooks that stop the scroll</div>
            </div>

            {/* analytics chart */}
            <div className="ap-chart">
              <div className="ap-chart-top"><span>CTR</span><span className="ap-chart-up">▲ 38%</span></div>
              <div className="ap-bars"><span /><span /><span /><span /><span /></div>
            </div>

            {/* sparkles */}
            <Sparkles className="ap-spark s1" size={20} />
            <Sparkles className="ap-spark s2" size={16} />
            <Sparkles className="ap-spark s3" size={22} />
            <Sparkles className="ap-spark s4" size={14} />

            {/* AI mascot */}
            <div className={`ap-bot${celebrating ? ' celebrate' : ''}`}>
              <span className="ap-bot-antenna" />
              <div className="ap-bot-head">
                <div className="ap-bot-face">
                  <span className="ap-eye"><span className="ap-pupil" ref={leftPupil} /></span>
                  <span className="ap-eye"><span className="ap-pupil" ref={rightPupil} /></span>
                </div>
                <div className="ap-bot-cheeks"><span className="ap-cheek" /><span className="ap-cheek" /></div>
                <span className="ap-bot-mouth" />
              </div>
              <div className="ap-bot-body"><span /></div>
            </div>

            {/* confetti on success */}
            <div className="ap-confetti" aria-hidden="true">
              {confetti.map((c, i) => (
                <i key={i} style={{
                  left: c.left, background: c.color, animationDelay: c.delay,
                  '--cx': c.cx, '--cy': c.cy, '--cr': c.cr,
                }} />
              ))}
            </div>
          </div>
        </div>

        <div className="ap-trust">
          <span><ShieldCheck size={15} /> Enterprise-grade privacy</span>
          <span><Zap size={15} /> Campaigns in seconds</span>
          <span><TrendingUp size={15} /> Built to convert</span>
        </div>
      </section>

      {/* ===================== RIGHT: auth form ===================== */}
      <section className="ap-panel">
        <div className="ap-card-auth">
          <div className="ap-brand ap-mobile-brand" style={{ marginBottom: 18 }}>
            <span className="ap-brand-mark"><Sparkles size={20} /></span>
            <span className="ap-brand-name">AI Marketing Studio</span>
          </div>

          <div className="ap-tabs" role="tablist" aria-label="Authentication mode">
            <span className={`ap-tab-glider${isSignup ? ' signup' : ''}`} />
            <button type="button" role="tab" aria-selected={!isSignup}
              className={`ap-tab${!isSignup ? ' active' : ''}`} onClick={() => switchMode('login')}>
              Login
            </button>
            <button type="button" role="tab" aria-selected={isSignup}
              className={`ap-tab${isSignup ? ' active' : ''}`} onClick={() => switchMode('signup')}>
              Sign up
            </button>
          </div>

          <div className="ap-head">
            <h2>{isSignup ? 'Start creating AI campaigns' : 'Welcome back'}</h2>
            <p>
              {isSignup
                ? 'Your AI marketing workspace starts here. Spin up ads, emails, and social posts in seconds.'
                : 'Log in to generate high-converting ads, emails, social posts, and campaign ideas.'}
            </p>
          </div>

          <form className="ap-form" onSubmit={handleSubmit}>
            {isSignup && (
              <div className="ap-field-group">
                <label htmlFor="ap-name">Full name or company</label>
                <div className="ap-input-wrap">
                  <User size={18} />
                  <input id="ap-name" className="ap-input" type="text" autoComplete="organization"
                    placeholder="Acme Marketing Co." value={form.name} onChange={update('name')} required />
                </div>
              </div>
            )}

            <div className="ap-field-group">
              <label htmlFor="ap-email">Email</label>
              <div className="ap-input-wrap">
                <Mail size={18} />
                <input id="ap-email" className="ap-input" type="email" autoComplete="email"
                  placeholder="you@company.com" value={form.email} onChange={update('email')} required />
              </div>
            </div>

            <div className="ap-field-group">
              <label htmlFor="ap-password">Password</label>
              <div className="ap-input-wrap">
                <Lock size={18} />
                <input id="ap-password" className="ap-input" type={showPw ? 'text' : 'password'}
                  autoComplete={isSignup ? 'new-password' : 'current-password'}
                  placeholder={isSignup ? 'Create a password' : 'Enter your password'}
                  value={form.password} onChange={update('password')} required minLength={6} />
                <button type="button" className="ap-pw-toggle" onClick={() => setShowPw((s) => !s)}
                  aria-label={showPw ? 'Hide password' : 'Show password'}>
                  {showPw ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>
            </div>

            {!isSignup && (
              <div className="ap-row-between">
                <label className="ap-check"><input type="checkbox" defaultChecked /> Remember me</label>
                <a className="ap-link" href="#reset" onClick={(e) => e.preventDefault()}>Forgot password?</a>
              </div>
            )}

            <button type="submit" className="ap-cta" disabled={submitting}>
              {submitting ? (
                <><span className="ap-spinner" /><span>{isSignup ? 'Creating your account…' : 'Logging in…'}</span></>
              ) : (
                <><span>{isSignup ? 'Create my account' : 'Log in'}</span><ArrowRight size={18} /></>
              )}
            </button>
          </form>

          <div className="ap-divider">OR</div>

          <button type="button" className="ap-google" onClick={handleSubmit} disabled={submitting}>
            <GoogleIcon /> Continue with Google
          </button>

          <p className="ap-switch">
            {isSignup ? 'Already have an account?' : 'New to AI Marketing Studio?'}{' '}
            <button type="button" onClick={() => switchMode(isSignup ? 'login' : 'signup')}>
              {isSignup ? 'Log in' : 'Create one free'}
            </button>
          </p>

          {isSignup && (
            <p className="ap-terms">
              By creating an account you agree to our{' '}
              <a href="#terms" onClick={(e) => e.preventDefault()}>Terms</a> and{' '}
              <a href="#privacy" onClick={(e) => e.preventDefault()}>Privacy Policy</a>.
            </p>
          )}
          {!isSignup && (
            <p className="ap-terms"><Check size={12} style={{ verticalAlign: '-2px' }} /> No credit card needed to explore the workspace.</p>
          )}
        </div>
      </section>
    </div>
  );
}

function GoogleIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true">
      <path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.6 29.3 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.9 1.2 8 3.1l5.7-5.7C34.1 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.3-.4-3.5z" />
      <path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 16 19 12 24 12c3.1 0 5.9 1.2 8 3.1l5.7-5.7C34.1 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z" />
      <path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.5-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.3 0-9.7-3.4-11.3-8.1l-6.5 5C9.5 39.6 16.2 44 24 44z" />
      <path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.1-4 5.6l6.2 5.2C41.4 35.5 44 30.2 44 24c0-1.3-.1-2.3-.4-3.5z" />
    </svg>
  );
}

export default AuthPage;
