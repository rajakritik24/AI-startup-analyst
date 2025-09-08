import React, { useState } from 'react';
import axios from 'axios';

const FileUpload = ({ onUploadSuccess }) => {
    const [file, setFile] = useState(null);
    const [error, setError] = useState('');
    const [message, setMessage] = useState('');

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
        setError('');
        setMessage('');
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!file) {
            setError('Please select a file first.');
            return;
        }

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await axios.post('http://localhost:8000/upload/', formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });
            setMessage(`Analysis complete for ${response.data.filename}!`);
            onUploadSuccess(); // Callback to refresh the list
            setFile(null);
            e.target.reset();
        } catch (err) {
            const detail = err.response?.data?.detail || 'An unexpected error occurred.';
            setError(`Upload failed: ${detail}`);
            console.error(err);
        }
    };

    return (
        <div className="upload-section">
            <h2>Upload Transcript for Analysis</h2>
            <form onSubmit={handleSubmit}>
                <input type="file" onChange={handleFileChange} />
                <button type="submit">Analyze</button>
            </form>
            {error && <p className="error">{error}</p>}
            {message && <p className="message">{message}</p>}
        </div>
    );
};

export default FileUpload;
