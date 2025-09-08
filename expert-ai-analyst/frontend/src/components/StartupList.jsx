import React, { useState, useEffect } from 'react';
import axios from 'axios';

const StartupList = ({ onSelectStartup, refreshKey }) => {
    const [startups, setStartups] = useState([]);
    const [error, setError] = useState('');

    useEffect(() => {
        const fetchStartups = async () => {
            try {
                const response = await axios.get('http://localhost:8000/startups/');
                setStartups(response.data);
            } catch (err) {
                setError('Failed to fetch startups.');
                console.error(err);
            }
        };

        fetchStartups();
    }, [refreshKey]); // Refetch when refreshKey changes

    return (
        <div className="list-section">
            <h2>Analyzed Startups</h2>
            {error && <p className="error">{error}</p>}
            <ul>
                {startups.length > 0 ? (
                    startups.map((startup) => (
                        <li key={startup.id} onClick={() => onSelectStartup(startup.id)}>
                            {startup.filename}
                        </li>
                    ))
                ) : (
                    <p>No startups analyzed yet. Upload a file to begin.</p>
                )}
            </ul>
        </div>
    );
};

export default StartupList;
