import React, { useState, useEffect } from 'react';
import UploadPDF from '../components/UploadPDF';
import { FileText, Database, HardDrive, RefreshCw, CheckCircle, HelpCircle, ExternalLink, Cloud, Trash2, Download } from 'lucide-react';
import axios from 'axios';
import { API_BASE_URL } from '../api/config';

function Documents() {
  const [pdfs, setPdfs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [deletingFile, setDeletingFile] = useState(null);

  const fetchPdfs = async () => {
    setLoading(true);
    try {
      const response = await axios.get(`${API_BASE_URL}/api/pdf/list`);
      setPdfs(response.data);
    } catch (err) {
      console.error("Failed to load PDF list:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPdfs();
  }, []);

  const handleUploadSuccess = () => {
    fetchPdfs();
  };

  const handleDelete = async (filename) => {
    if (!window.confirm(`Delete "${filename}" from the vector store, Cloudinary, and local disk?`)) return;

    setDeletingFile(filename);
    try {
      await axios.delete(`${API_BASE_URL}/api/pdf/${encodeURIComponent(filename)}`);
      setPdfs(prev => prev.filter(p => p.filename !== filename));
    } catch (err) {
      console.error("Failed to delete PDF:", err);
      alert(`Error deleting "${filename}": ${err?.response?.data?.detail || err.message}`);
    } finally {
      setDeletingFile(null);
    }
  };

  return (
    <div className="flex-1 min-w-0 overflow-y-auto bg-[#FCFCFC] p-4 sm:p-6 md:p-8">
      <div className="max-w-4xl mx-auto flex flex-col gap-8">

        {/* Header */}
        <div>
          <h2 className="text-xl font-bold text-dark m-0">Unstructured Document Indexing (RAG)</h2>
          <p className="text-sm text-gray-400 mt-1">Upload reports, policies, or guidelines to extract text, create vector embeddings in ChromaDB, and store original files in Cloudinary.</p>
        </div>

        {/* Upload Component */}
        <UploadPDF onUploadSuccess={handleUploadSuccess} />

        {/* Existing PDFs Catalog */}
        <div className="bg-white border border-gray-100 rounded-3xl p-6 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-gray-50 pb-4 mb-6">
            <div className="flex items-center gap-2">
              <Database className="w-5 h-5 text-primary" />
              <h3 className="text-sm font-bold text-dark">Vector Store Index (ChromaDB &amp; Cloudinary)</h3>
            </div>
            <button
              onClick={fetchPdfs}
              className="text-gray-400 hover:text-primary transition-colors"
              title="Refresh vector list"
              disabled={loading}
            >
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            </button>
          </div>

          {pdfs.length === 0 ? (
            <div className="text-center py-12 text-gray-400 text-sm bg-secondary/20 rounded-2xl border border-gray-100/50">
              <FileText className="w-8 h-8 text-gray-300 mx-auto mb-2" />
              <p className="font-semibold">No documents indexed yet</p>
              <p className="text-xs text-gray-400 mt-0.5">Vector database is currently empty.</p>
            </div>
          ) : (
            <div className="flex flex-col gap-3">
              {pdfs.map((pdf, idx) => (
                <div
                  key={idx}
                  className="flex flex-col items-stretch gap-3 p-4 rounded-2xl bg-secondary/25 border border-gray-100 hover:bg-secondary/40 transition-colors sm:flex-row sm:items-center sm:justify-between"
                >
                  <div className="flex items-center gap-3 overflow-hidden pr-4">
                    <div className="bg-primary/10 text-primary p-2.5 rounded-xl shrink-0">
                      <FileText className="w-5 h-5" />
                    </div>
                    <div className="overflow-hidden">
                      <h4 className="text-xs font-bold text-dark truncate">{pdf.filename}</h4>
                      <div className="flex items-center gap-4 text-[10px] text-gray-400 mt-1 font-medium">
                        {pdf.stats?.char_count > 0 && (
                          <span className="flex items-center gap-1">
                            <HardDrive className="w-3.5 h-3.5" />
                            {(pdf.stats.char_count / 1000).toFixed(1)}k chars
                          </span>
                        )}
                        {pdf.stats?.chunk_count > 0 && (
                          <span>{pdf.stats.chunk_count} chunks</span>
                        )}
                        {pdf.bytes > 0 && (
                          <span>{(pdf.bytes / 1024).toFixed(0)} KB</span>
                        )}
                        {pdf.url && (
                          <span className="flex items-center gap-1 text-sky-600 font-semibold">
                            <Cloud className="w-3.5 h-3.5" />
                            Cloudinary
                          </span>
                        )}
                      </div>
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center gap-2 shrink-0">
                    {/* View — opens PDF inline in browser (Cloudinary image type) */}
                    {pdf.view_url && (
                      <a
                        href={pdf.view_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex items-center gap-1 bg-sky-50 hover:bg-sky-100 text-sky-700 px-3 py-1 rounded-xl text-[10px] font-bold border border-sky-200 transition-colors"
                        title="View PDF in browser"
                      >
                        <ExternalLink className="w-3 h-3" />
                        View
                      </a>
                    )}
                    {/* Download — fl_attachment forces browser download */}
                    {(pdf.download_url || pdf.url) && (
                      <a
                        href={pdf.download_url || pdf.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="flex items-center gap-1 bg-gray-50 hover:bg-gray-100 text-gray-600 px-3 py-1 rounded-xl text-[10px] font-bold border border-gray-200 transition-colors"
                        title="Download original PDF"
                      >
                        <Download className="w-3 h-3" />
                        Download
                      </a>
                    )}
                    <div className="flex items-center gap-1.5 bg-emerald-50 text-emerald-600 px-3 py-1 rounded-xl text-[10px] font-bold border border-emerald-100">
                      <CheckCircle className="w-3.5 h-3.5 fill-emerald-50" />
                      Indexed
                    </div>
                    <button
                      onClick={() => handleDelete(pdf.filename)}
                      disabled={deletingFile === pdf.filename}
                      className="flex items-center gap-1 bg-red-50 hover:bg-red-100 text-red-500 px-3 py-1 rounded-xl text-[10px] font-bold border border-red-100 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                      title="Delete this document"
                    >
                      {deletingFile === pdf.filename ? (
                        <RefreshCw className="w-3 h-3 animate-spin" />
                      ) : (
                        <Trash2 className="w-3 h-3" />
                      )}
                      {deletingFile === pdf.filename ? 'Deleting…' : 'Delete'}
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Guidelines Helper */}
        <div className="bg-primary/5 border border-primary/10 rounded-3xl p-6 flex gap-4">
          <div className="bg-primary/10 text-primary p-3 rounded-2xl shrink-0 h-fit">
            <HelpCircle className="w-6 h-6" />
          </div>
          <div>
            <h4 className="text-sm font-bold text-dark">Semantic Retrieval inside Chat</h4>
            <p className="text-xs text-gray-600 leading-relaxed mt-1">
              Once documents are listed above as <strong>Indexed</strong>, you can query them directly in the chat workspace.
              The agent will dynamically fetch the relevant text sections from ChromaDB and provide accurate insights.
            </p>
          </div>
        </div>

      </div>
    </div>
  );
}

export default Documents;
