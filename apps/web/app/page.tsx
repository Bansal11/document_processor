'use client';

import React from 'react';
import { useState, useEffect } from 'react';

interface HistoryRecord {
  id: number;
  filename: string;
  format: string;
  status: string;
  processed_at: string;
  processing_time: number | null;
  page_count: number | null;
}

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [history, setHistory] = useState<HistoryRecord[]>([]);
  const [activeTab, setActiveTab] = useState<'upload' | 'history'>('upload');

  const API_URL = 'http://localhost:8000';

  useEffect(() => {
    fetchHistory();
    // Poll for history updates if active
    const interval = setInterval(fetchHistory, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchHistory = async () => {
    try {
      const response = await fetch(`${API_URL}/history`);
      if (response.ok) {
        const data = await response.json();
        setHistory(data);
      }
    } catch (err) {
      console.error('Failed to fetch history:', err);
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setLoading(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append('file', file);

    try {
      const response = await fetch(`${API_URL}/upload`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Upload failed');
      }

      const data = await response.json();
      // If immediate results are returned (older API)
      if (data.metadata) {
        setResult(data);
      } else {
        // New API: Queued
        setActiveTab('history');
        fetchHistory();
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const viewDetails = async (id: number) => {
    try {
      const response = await fetch(`${API_URL}/results/${id}`);
      if (response.ok) {
        const data = await response.json();
        setResult(data.result);
        setActiveTab('upload'); // Switch back to see result
      }
    } catch (err) {
      setError('Failed to fetch details');
    }
  };

  return (
    <main className="min-h-screen p-8 bg-gray-50 font-sans">
      <div className="max-w-5xl mx-auto">
        <header className="mb-12 text-center">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">Document Processor</h1>
          <p className="text-gray-600">Enterprise-grade document analysis Monorepo.</p>
        </header>

        {/* Tabs */}
        <div className="flex space-x-4 mb-8 border-b border-gray-200">
          <button
            onClick={() => setActiveTab('upload')}
            className={`py-2 px-4 font-medium transition-colors ${
              activeTab === 'upload' ? 'text-blue-600 border-b-2 border-blue-600' : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            Processor
          </button>
          <button
            onClick={() => setActiveTab('history')}
            className={`py-2 px-4 font-medium transition-colors ${
              activeTab === 'history' ? 'text-blue-600 border-b-2 border-blue-600' : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            History Dashboard
          </button>
        </div>

        {activeTab === 'upload' ? (
          <>
            <section className="bg-white p-8 rounded-xl shadow-sm border border-gray-200 mb-8">
              <div className="flex flex-col items-center justify-center p-12 border-2 border-dashed border-gray-300 rounded-lg hover:border-blue-500 transition-colors cursor-pointer bg-gray-50">
                <input 
                  type="file" 
                  className="hidden" 
                  id="fileInput" 
                  onChange={handleFileChange}
                  accept=".pdf,.txt"
                />
                <label htmlFor="fileInput" className="cursor-pointer text-center">
                  <svg className="w-12 h-12 text-gray-400 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                  </svg>
                  <span className="text-lg font-medium text-gray-700">
                    {file ? file.name : "Click to upload or drag and drop"}
                  </span>
                  <p className="text-sm text-gray-500 mt-1">PDF or TXT files supported (Max 10MB)</p>
                </label>
              </div>

              <button
                onClick={handleUpload}
                disabled={!file || loading}
                className={`mt-6 w-full py-3 px-6 rounded-lg font-semibold text-white transition-all ${
                  !file || loading ? 'bg-gray-400 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700 shadow-md'
                }`}
              >
                {loading ? 'Processing...' : 'Process Document'}
              </button>
            </section>

            {error && (
              <div className="p-4 bg-red-50 text-red-700 rounded-lg border border-red-200 mb-8">
                <strong>Error:</strong> {error}
              </div>
            )}

            {result && (
              <section className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden animate-in fade-in duration-500">
                <div className="px-6 py-4 bg-gray-50 border-b border-gray-200 flex justify-between items-center">
                  <h2 className="text-lg font-semibold text-gray-800">Extraction Results</h2>
                  <button onClick={() => setResult(null)} className="text-gray-400 hover:text-gray-600">✕</button>
                </div>
                <div className="p-6">
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-8">
                    <div className="p-4 bg-blue-50 rounded-lg">
                      <h3 className="text-xs font-bold text-blue-600 uppercase tracking-wider mb-2">Metadata</h3>
                      <div className="space-y-1">
                        <p className="text-gray-900"><span className="font-semibold text-sm">Format:</span> {result.metadata.format}</p>
                        {result.metadata.page_count && <p className="text-gray-900"><span className="font-semibold text-sm">Pages:</span> {result.metadata.page_count}</p>}
                        {result.metadata.char_count && <p className="text-gray-900"><span className="font-semibold text-sm">Characters:</span> {result.metadata.char_count}</p>}
                      </div>
                    </div>
                    <div className="p-4 bg-green-50 rounded-lg">
                      <h3 className="text-xs font-bold text-green-600 uppercase tracking-wider mb-2">Entities</h3>
                      <div className="flex flex-wrap gap-2">
                        {result.entities.keywords.length > 0 ? (
                          result.entities.keywords.map((kw: string, i: number) => (
                            <span key={i} className="px-3 py-1 bg-green-100 text-green-700 rounded-full text-xs font-bold">
                              {kw}
                            </span>
                          ))
                        ) : (
                          <span className="text-gray-400 italic text-sm">No keywords matched</span>
                        )}
                      </div>
                    </div>
                  </div>

                  <div>
                    <h3 className="text-xs font-bold text-gray-500 uppercase tracking-wider mb-4">Structured JSON Payload</h3>
                    <pre className="p-4 bg-gray-900 text-green-400 rounded-lg overflow-x-auto text-sm leading-relaxed max-h-96 overflow-y-auto scrollbar-thin scrollbar-thumb-gray-700">
                      {JSON.stringify(result, null, 2)}
                    </pre>
                  </div>
                </div>
              </section>
            )}
          </>
        ) : (
          <section className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
            <table className="w-full text-left">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="px-6 py-4 text-xs font-bold text-gray-500 uppercase">Document</th>
                  <th className="px-6 py-4 text-xs font-bold text-gray-500 uppercase">Format</th>
                  <th className="px-6 py-4 text-xs font-bold text-gray-500 uppercase">Status</th>
                  <th className="px-6 py-4 text-xs font-bold text-gray-500 uppercase">Date</th>
                  <th className="px-6 py-4 text-xs font-bold text-gray-500 uppercase text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {history.map((record) => (
                  <tr key={record.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-6 py-4 font-medium text-gray-900">{record.filename}</td>
                    <td className="px-6 py-4"><span className="px-2 py-1 bg-gray-100 text-gray-600 rounded text-xs uppercase">{record.format}</span></td>
                    <td className="px-6 py-4">
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                        record.status === 'completed' ? 'bg-green-100 text-green-800' : 
                        record.status === 'failed' ? 'bg-red-100 text-red-800' : 'bg-yellow-100 text-yellow-800 animate-pulse'
                      }`}>
                        {record.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-500">{new Date(record.processed_at).toLocaleDateString()}</td>
                    <td className="px-6 py-4 text-right">
                      {record.status === 'completed' && (
                        <button 
                          onClick={() => viewDetails(record.id)}
                          className="text-blue-600 hover:text-blue-800 font-semibold text-sm"
                        >
                          View Results
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
                {history.length === 0 && (
                  <tr>
                    <td colSpan={5} className="px-6 py-12 text-center text-gray-500 italic">No processing history yet.</td>
                  </tr>
                )}
              </tbody>
            </table>
          </section>
        )}
      </div>
    </main>
  );
}
