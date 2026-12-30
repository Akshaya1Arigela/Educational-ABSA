import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { errorMessage } from '../api/client';
import { useAuth } from '../context/AuthContext';

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ email: '', password: '' });
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const onSubmit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    try {
      await login(form.email, form.password);
      navigate('/overview');
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-wrap">
      <form className="auth-card" onSubmit={onSubmit}>
        <div className="auth-logo">
          <div className="brand-mark">EC</div>
          <div>
            <h1>EduConnect</h1>
            <div className="brand-sub" style={{ color: 'var(--muted)' }}>
              ABSA Intelligence
            </div>
          </div>
        </div>
        <p className="sub">Sign in to explore aspect-wise campus sentiment across institutions.</p>
        {error && <div className="alert error">{error}</div>}
        <label>Email</label>
        <input
          type="email"
          required
          value={form.email}
          onChange={(e) => setForm({ ...form, email: e.target.value })}
          placeholder="you@example.com"
        />
        <label>Password</label>
        <input
          type="password"
          required
          value={form.password}
          onChange={(e) => setForm({ ...form, password: e.target.value })}
          placeholder="••••••••"
        />
        <button className="btn" disabled={busy} style={{ width: '100%', marginTop: 18 }}>
          {busy ? <span className="spin" /> : null}
          {busy ? 'Signing in…' : 'Sign in'}
        </button>
        <p className="sub" style={{ marginTop: 16 }}>
          New to EduConnect? <Link to="/register">Create an account</Link>
        </p>
      </form>
    </div>
  );
}
