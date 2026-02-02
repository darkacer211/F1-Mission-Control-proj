import React, { useState } from 'react';
import api from '../api';

const FlightUploader = ({ onUploadSuccess }) => {
    const [file, setFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
        setError('');
    };

    const handleUpload = async () => {
        if (!file) return;

        setLoading(true);
        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await api.post('upload/', formData, {
                headers: { 'Content-Type': 'multipart/form-data' },
            });
            onUploadSuccess(response.data);
            setFile(null);
        } catch (err) {
            console.error(err);
            setError('Upload failed. Check format.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="p-6 bg-gray-800 rounded-lg shadow-lg border border-gray-700">
            <h2 className="text-xl font-bold mb-4 text-purple-400">Upload Flight Log</h2>
            <div className="flex flex-col space-y-4">
                <input
                    type="file"
                    accept=".csv"
                    onChange={handleFileChange}
                    className="block w-full text-sm text-gray-400
            file:mr-4 file:py-2 file:px-4
            file:rounded-full file:border-0
            file:text-sm file:font-semibold
            file:bg-purple-600 file:text-white
            hover:file:bg-purple-700
          "
                />
                {error && <p className="text-red-500 text-sm">{error}</p>}
                <button
                    onClick={handleUpload}
                    disabled={!file || loading}
                    className={`py-2 px-4 rounded font-bold transition-colors ${!file || loading
                            ? 'bg-gray-600 cursor-not-allowed'
                            : 'bg-green-500 hover:bg-green-600 text-white'
                        }`}
                >
                    {loading ? 'Processing...' : 'Upload & Analyze'}
                </button>
            </div>
        </div>
    );
};

export default FlightUploader;
