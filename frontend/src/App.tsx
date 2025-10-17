import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { NetworkMap } from './components/NetworkMap';
import { Dashboard } from './components/Dashboard';
import { AIChat } from './components/AIChat';
import { Navigation } from './components/Navigation';
import { useNetworkStore } from './stores/networkStore';

function App() {
  const { isConnected } = useNetworkStore();

  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <Navigation />
        
        <main className="container mx-auto px-4 py-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/network" element={<NetworkMap />} />
            <Route path="/ai" element={<AIChat />} />
          </Routes>
        </main>

        <Toaster 
          position="top-right"
          toastOptions={{
            duration: 4000,
            style: {
              background: '#363636',
              color: '#fff',
            },
          }}
        />
      </div>
    </Router>
  );
}

export default App;
