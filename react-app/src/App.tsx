// react-app/src/App.js
import React from 'react';
import MapTracker from './components/MapTracker';
import './App.css'; // veya projenizin ana stil dosyası

function App() {
  return (
    <div className="App">
      <header className="App-header">
        <h1>Robot Konum Takibi</h1>
      </header>
      <main>
        <MapTracker />
      </main>
    </div>
  );
}

export default App;