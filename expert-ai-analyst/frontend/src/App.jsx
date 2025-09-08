import React, { useState, useEffect } from 'react';
import axios from 'axios';
import FileUpload from './components/FileUpload';
import StartupList from './components/StartupList';
import StartupDetail from './components/StartupDetail';
import './App.css';

function App() {
    const [selectedStartupId, setSelectedStartupId] = useState(null);
    const [selectedStartup, setSelectedStartup] = useState(null);
    const [refreshKey, setRefreshKey] = useState(0); // State to trigger list refresh

    useEffect(() => {
        if (selectedStartupId === null) {
            setSelectedStartup(null);
            return;
        }

        const fetchStartupDetail = async () => {
            try {
                const response = await axios.get(`http://localhost:8000/startups/${selectedStartupId}`);
                setSelectedStartup(response.data);
            } catch (error) {
                console.error("Failed to fetch startup details", error);
                setSelectedStartup(null);
            }
        };

        fetchStartupDetail();
    }, [selectedStartupId]);

    const handleUploadSuccess = () => {
        setRefreshKey(oldKey => oldKey + 1); // Increment key to trigger refresh
    };

    return (
        <div className="App">
            <header className="App-header">
                <h1>Expert AI Analyst</h1>
                <p>Upload pitch decks and transcripts to get AI-powered insights.</p>
            </header>
            <main>
                <FileUpload onUploadSuccess={handleUploadSuccess} />
                <div className="content-area">
                    <StartupList onSelectStartup={setSelectedStartupId} refreshKey={refreshKey} />
                    <StartupDetail startup={selectedStartup} />
                </div>
            </main>
        </div>
    );
}

export default App;