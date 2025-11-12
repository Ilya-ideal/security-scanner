import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Dashboard from './components/Dashboard';
import FileUpload from './components/FileUpload';
import ScanHistory from './components/ScanHistory';
import ScanDetails from './components/ScanDetails';
import Navbar from './components/Navbar';
import { ScanProvider } from './context/ScanContext';

function App() {
  return (
    <ScanProvider>
      <Router>
        <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
          <Navbar />
          <div className="container mx-auto px-4 py-8">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/upload" element={<FileUpload />} />
              <Route path="/history" element={<ScanHistory />} />
              <Route path="/scan/:scanId" element={<ScanDetails />} />
            </Routes>
          </div>
        </div>
      </Router>
    </ScanProvider>
  );
}

export default App;