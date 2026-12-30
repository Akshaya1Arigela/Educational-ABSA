import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { errorMessage } from '../api/client';
import { useAuth } from '../context/AuthContext';

export default function Register() {
  const { register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ full_name: '', email: '', password: '' });
  const [error, setError] = useState('');
  const [info, setInfo] = useState('');
  const [busy, setBusy] = useState(false);

  const onSubmit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    setInfo('');
    try {
      const data = await register(form.email, form.password, form.full_name);
      if (data.access_token) {
        navigate('/overview');
      } else {
        setInfo('Account created. Check your email to confirm, then sign in.');
      }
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
            <h1>Create account</h1>
            <div className="brand-sub" style={{ color: 'var(--muted)' }}>
              EduConnect · ABSA Intelligence
            </div>
          </div>
        </div>
        <p className="sub">Register to submit reviews and unlock institution comparisons.</p>
        {error && <div className="alert error">{error}</div>}
        {info && <div className="alert ok">{info}</div>}
        <label>Full name</label>
        <input
          value={form.full_name}
          onChange={(e) => setForm({ ...form, full_name: e.target.value })}
          placeholder="Akshaya"
        />
        <label>Email</label>
        <input
          type="email"
          required
          value={form.email}
          onChange={(e) => setForm({ ...form, email: e.target.value })}
          placeholder="you@example.com"
        />
        <label>Password (min 6 characters)</label>
        <input
          type="password"
          required
          minLength={6}
          value={form.password}
          onChange={(e) => setForm({ ...form, password: e.target.value })}
          placeholder="••••••••"
        />
        <button className="btn" disabled={busy} style={{ width: '100%', marginTop: 18 }}>
          {busy ? <span className="spin" /> : null}
          {busy ? 'Creating…' : 'Register'}
        </button>
        <p className="sub" style={{ marginTop: 16 }}>
          Already registered? <Link to="/login">Sign in</Link>
        </p>
      </form>
    </div>
  );
}
