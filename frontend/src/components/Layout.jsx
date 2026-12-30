import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import Icon from './Icons';
import { useAuth } from '../context/AuthContext';

const NAV = [
  { section: 'Analysis' },
  { to: '/overview', label: 'Overview', icon: 'grid' },
  { to: '/', label: 'Institution analysis', icon: 'building', end: true },
  { to: '/compare', label: 'Compare', icon: 'compare' },
  { section: 'Tools' },
  { to: '/analyze', label: 'Analyse a review', icon: 'sparkles' },
];

export default function Layout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const initials = (user?.email || 'U').slice(0, 2).toUpperCase();

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">EC</div>
          <div>
            <div className="brand-name">EduConnect</div>
            <div className="brand-sub">ABSA Intelligence</div>
          </div>
        </div>

        {NAV.map((item, i) =>
          item.section ? (
            <div className="nav-section" key={`s${i}`}>
              {item.section}
            </div>
          ) : (
            <NavLink key={item.to} to={item.to} end={item.end}>
              <Icon name={item.icon} />
              {item.label}
            </NavLink>
          )
        )}

        <div className="spacer" />

        <div className="user-chip">
          <div className="avatar">{initials}</div>
          <div className="meta">
            <div className="name">Signed in</div>
            <div className="mail">{user?.email}</div>
          </div>
        </div>
        <button className="btn ghost" onClick={handleLogout} style={{ width: '100%' }}>
          <Icon name="logout" size={16} /> Sign out
        </button>
      </aside>

      <main className="main">
        <Outlet />
      </main>
    </div>
  );
}
