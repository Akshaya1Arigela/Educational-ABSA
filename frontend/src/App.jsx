import { Navigate, Route, Routes, useLocation } from 'react-router-dom';
import Layout from './components/Layout';
import { useAuth } from './context/AuthContext';
import Analyze from './pages/Analyze';
import Compare from './pages/Compare';
import Dashboard from './pages/Dashboard';
import Login from './pages/Login';
import Overview from './pages/Overview';
import Register from './pages/Register';

function RequireAuth({ children }) {
  const { user } = useAuth();
  const location = useLocation();
  if (!user) return <Navigate to="/login" state={{ from: location }} replace />;
  return children;
}

export default function App() {
  const { user } = useAuth();
  return (
    <Routes>
      <Route path="/login" element={user ? <Navigate to="/overview" replace /> : <Login />} />
      <Route path="/register" element={user ? <Navigate to="/overview" replace /> : <Register />} />
      <Route
        path="/"
        element={
          <RequireAuth>
            <Layout />
          </RequireAuth>
        }
      >
        <Route path="overview" element={<Overview />} />
        <Route index element={<Dashboard />} />
        <Route path="compare" element={<Compare />} />
        <Route path="analyze" element={<Analyze />} />
      </Route>
      <Route path="*" element={<Navigate to="/overview" replace />} />
    </Routes>
  );
}
