import { Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/common/Layout';
import Dashboard from './components/Dashboard/Dashboard';
import IncidentsList from './components/Incidents/IncidentsList';
import IncidentDetail from './components/Incidents/IncidentDetail';
import PostmortemEditor from './components/Postmortem/PostmortemEditor';
import Settings from './components/Settings/Settings';

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/incidents" element={<IncidentsList />} />
        <Route path="/incidents/:id" element={<IncidentDetail />} />
        <Route path="/postmortems/:id" element={<PostmortemEditor />} />
        <Route path="/settings" element={<Settings />} />
        <Route path="*" element={<Navigate to="/dashboard" replace />} />
      </Routes>
    </Layout>
  );
}

export default App;
