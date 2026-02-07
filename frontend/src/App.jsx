import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import Sidebar from './components/Sidebar';
import Surveillance from './pages/Surveillance';
import AccidentDetection from './pages/AccidentDetection';
import WeaponDetection from './pages/WeaponDetection';
import ExplosionDetection from './pages/ExplosionDetection';
import ViolenceDetection from './pages/ViolenceDetection';
import CrimeAnalysis from './pages/CrimeAnalysis';
import './styles/App.css';

function App() {
  return (
    <Router>
      <AuthProvider>
        <div className="app">
          <Sidebar />
          <div className="main-content">
            <Routes>
              <Route path="/" element={<Surveillance />} />
              <Route path="/accident-detection" element={<AccidentDetection />} />
              <Route path="/weapon-detection" element={<WeaponDetection />} />
              <Route path="/explosion-detection" element={<ExplosionDetection />} />
              <Route path="/violence-detection" element={<ViolenceDetection />} />
              <Route path="/crime-analysis" element={<CrimeAnalysis />} />
            </Routes>
          </div>
        </div>
      </AuthProvider>
    </Router>
  );
}

export default App;
