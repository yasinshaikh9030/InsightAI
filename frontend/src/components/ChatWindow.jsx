import React, { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import { Send, Download, Sparkles, BrainCircuit, User, Pencil, Check, X, RotateCcw, MessageSquare } from 'lucide-react';
import axios from 'axios';
import Charts from './Charts';
import { API_BASE_URL } from '../api/config';
import logoImg from '../assets/insighAI logo.png';

function ChatWindow({ sessionId, onSessionCreated, refreshHistory, initialLoaded }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [editingIndex, setEditingIndex] = useState(null);
  const [editingText, setEditingText] = useState("");
  
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  // Scroll to bottom helper
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  // Load history when session changes or on initial mount
  useEffect(() => {
    // When sessionId is null or empty (New Chat), show empty fresh chat
    if (!sessionId) {
      setMessages([]);
      setInput("");
      setEditingIndex(null);
      setEditingText("");
      setError(null);
      return;
    }
    
    const fetchHistory = async () => {
      try {
        setLoading(true);
        setError(null);
        let endpoint = '';
        if (sessionId === 'all') {
          endpoint = `${API_BASE_URL}/api/chat/history/all`;
        } else {
          endpoint = `${API_BASE_URL}/api/chat/history/${sessionId}`;
        }

        const response = await axios.get(endpoint);
        setMessages(response.data || []);
      } catch (err) {
        // If empty or error, default to empty messages
        setMessages([]);
      } finally {
        setLoading(false);
      }
    };
    
    fetchHistory();
  }, [sessionId]);

  const handleSubmit = async (e) => {
    if (e) e.preventDefault();
    if (!input.trim()) return;

    const userMessage = input.trim();
    setInput("");
    setEditingIndex(null);
    setEditingText("");
    setError(null);
    setLoading(true);

    // Append user message locally immediately
    setMessages(prev => [...prev, { role: 'user', content: userMessage, timestamp: new Date().toISOString() }]);

    try {
      const activeSession = (sessionId && sessionId !== 'all') ? sessionId : null;
      const response = await axios.post(`${API_BASE_URL}/api/chat`, {
        message: userMessage,
        session_id: activeSession
      });

      const { response: reply, session_id: responseSessionId, charts } = response.data;
      
      // If a new session was created on the backend, propagate up
      if (!activeSession && onSessionCreated) {
        onSessionCreated(responseSessionId);
      }

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: reply,
        charts: charts || [],
        timestamp: new Date().toISOString()
      }]);

      if (refreshHistory) {
        refreshHistory();
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Agent was unable to respond. Please make sure the Groq API key is configured.");
    } finally {
      setLoading(false);
    }
  };

  // Start editing a user query (populates input bar & focuses)
  const handleStartEdit = (index, currentContent) => {
    setEditingIndex(index);
    setEditingText(currentContent);
    setInput(currentContent);
    if (inputRef.current) {
      inputRef.current.focus();
      inputRef.current.select();
    }
  };

  const handleCancelEdit = () => {
    setEditingIndex(null);
    setEditingText("");
    setInput("");
  };

  const downloadReport = async () => {
    const reportSession = (sessionId && sessionId !== 'all') ? sessionId : (messages.length > 0 ? messages[0].session_id : null);
    if (!reportSession) return;
    try {
      const response = await axios.get(`${API_BASE_URL}/api/chat/report/${reportSession}`, {
        responseType: 'blob',
      });
      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.setAttribute("href", url);
      link.setAttribute("download", `InsightAI_Report_${reportSession.substring(0, 8)}.pdf`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    } catch (err) {
      setError("Failed to compile report. Ensure you have an active conversation.");
    }
  };

  return (
    <div className="flex-1 min-w-0 bg-[#FCFCFC] h-full flex flex-col justify-between overflow-hidden">
      {/* Top Header */}
      <div className="bg-white border-b border-gray-100 px-4 py-3 sm:px-6 flex items-center justify-between shrink-0 gap-3">
        <div className="flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-primary" />
          <h2 className="text-sm font-bold text-dark truncate">
            {sessionId === 'all' ? 'All Historical Conversations' : 'Active Analytics Sandbox'}
          </h2>
          {sessionId === 'all' && (
            <span className="text-[10px] bg-primary/10 text-primary px-2.5 py-0.5 rounded-full font-bold">
              Global Feed
            </span>
          )}
        </div>
        {messages.length > 0 && (
          <button
            onClick={downloadReport}
            className="flex items-center gap-1.5 bg-white border border-gray-200 hover:border-primary/50 text-dark hover:text-primary font-bold text-xs px-3.5 py-1.8 rounded-xl shadow-sm hover:shadow transition-all duration-200"
          >
            <Download className="w-4 h-4" />
            <span className="hidden sm:inline">Export PDF</span>
          </button>
        )}
      </div>

      {/* Messages Feed */}
      <div className="flex-1 overflow-y-auto px-4 py-5 sm:px-6 sm:py-8 flex flex-col gap-5 sm:gap-6">
        {messages.length === 0 ? (
          <div className="flex-1 flex flex-col items-center justify-center text-center max-w-lg mx-auto py-10">
            <div className="w-20 h-20 rounded-3xl bg-primary/5 border border-primary/10 flex items-center justify-center p-3 mb-4 shadow-sm animate-bounce">
              <img src={logoImg} alt="InsightAI" className="w-full h-full object-contain" />
            </div>
            <h3 className="text-xl font-bold text-dark mb-1">Welcome to InsightAI</h3>
            <p className="text-sm text-gray-400 leading-relaxed mb-6">
              AI business intelligence agent with instant SQL analytics on PostgreSQL / SQLite and semantic search on your uploaded PDFs.
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full max-w-md">
              <button 
                onClick={() => setInput("Which product lines are performing best in regional sales?")}
                className="bg-white hover:bg-secondary/60 border border-gray-200 hover:border-primary/40 p-3.5 rounded-2xl text-left text-xs font-semibold text-gray-700 transition-all shadow-sm"
              >
                📊 "Which product lines are performing best?"
              </button>
              <button 
                onClick={() => setInput("Show total revenue and summary of top selling categories.")}
                className="bg-white hover:bg-secondary/60 border border-gray-200 hover:border-primary/40 p-3.5 rounded-2xl text-left text-xs font-semibold text-gray-700 transition-all shadow-sm"
              >
                📈 "Show revenue summary of top categories"
              </button>
            </div>
          </div>
        ) : (
          messages.map((msg, index) => {
            const isUser = msg.role === 'user';
            return (
              <div 
                key={index}
                className={`group relative flex gap-4 max-w-3xl animate-fade-in ${
                  isUser ? 'self-end flex-row-reverse' : 'self-start'
                }`}
              >
                {/* Avatar */}
                <div className={`w-8 h-8 rounded-full shrink-0 flex items-center justify-center text-white overflow-hidden ${
                  isUser ? 'bg-primary shadow shadow-primary/20' : 'bg-dark'
                }`}>
                  {isUser ? (
                    <User className="w-4 h-4" />
                  ) : (
                    <img src={logoImg} alt="AI" className="w-6 h-6 object-contain" />
                  )}
                </div>

                {/* Bubble content */}
                <div className="flex flex-col gap-3 max-w-[85%] relative">
                  <div className={`relative rounded-3xl p-5 border text-sm leading-relaxed ${
                    isUser 
                      ? 'bg-primary text-white border-transparent shadow shadow-primary/10 rounded-tr-none'
                      : 'bg-white text-dark border-gray-100 shadow-sm rounded-tl-none'
                  }`}>
                    {isUser ? (
                      <div className="flex flex-col gap-1">
                        <p className="whitespace-pre-line font-medium pr-6">{msg.content}</p>
                        
                        {/* Hover Edit Action Button */}
                        <button
                          onClick={() => handleStartEdit(index, msg.content)}
                          className="absolute top-3 right-3 opacity-0 group-hover:opacity-100 transition-opacity duration-150 p-1.5 rounded-lg bg-white/20 hover:bg-white/30 text-white shadow-sm flex items-center gap-1 text-[11px] font-bold"
                          title="Edit this query to fix typo or re-run"
                        >
                          <Pencil className="w-3.5 h-3.5" />
                          <span className="hidden sm:inline text-[10px]">Edit</span>
                        </button>
                      </div>
                    ) : (
                      <div className="prose prose-sm prose-primary break-words whitespace-pre-wrap max-w-none text-gray-800">
                        <ReactMarkdown 
                          components={{
                            h3: ({node, ...props}) => <h3 className="text-md font-bold text-dark mt-4 mb-2 first:mt-0" {...props} />,
                            p: ({node, ...props}) => <p className="mb-2.5 last:mb-0" {...props} />,
                            ul: ({node, ...props}) => <ul className="list-disc pl-5 mb-2.5" {...props} />,
                            li: ({node, ...props}) => <li className="mb-1" {...props} />,
                            table: ({node, ...props}) => (
                              <div className="overflow-x-auto my-3 border border-gray-100 rounded-xl">
                                <table className="w-full text-xs text-left text-gray-700 divide-y divide-gray-100" {...props} />
                              </div>
                            ),
                            th: ({node, ...props}) => <th className="bg-secondary/60 px-3 py-2 font-bold text-dark" {...props} />,
                            td: ({node, ...props}) => <td className="px-3 py-2 border-t border-gray-50" {...props} />,
                          }}
                        >
                          {msg.content}
                        </ReactMarkdown>
                      </div>
                    )}
                  </div>
                  
                  {/* Inline Charts */}
                  {!isUser && msg.charts && msg.charts.length > 0 && (
                    <div className="flex flex-col gap-4 mt-2">
                      {msg.charts.map((c, cIdx) => (
                        <Charts key={cIdx} chart={c} />
                      ))}
                    </div>
                  )}
                </div>
              </div>
            );
          })
        )}

        {/* Loading Bubble */}
        {loading && (
          <div className="flex gap-4 max-w-md self-start animate-fade-in">
            <div className="w-8 h-8 rounded-full bg-dark shrink-0 flex items-center justify-center text-white overflow-hidden">
              <img src={logoImg} alt="AI" className="w-6 h-6 object-contain animate-spin" />
            </div>
            <div className="flex flex-col gap-2">
              <div className="bg-white text-dark border border-gray-100 rounded-3xl rounded-tl-none p-5 shadow-sm">
                <div className="flex items-center gap-3">
                  <div className="flex gap-1.5 items-center">
                    <div className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                    <div className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                    <div className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                  </div>
                  <span className="text-xs text-gray-400 font-medium">InsightAI is analyzing data &amp; generating insights...</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Error message */}
        {error && (
          <div className="bg-rose-50 border border-rose-100 text-rose-700 px-4 py-3 rounded-2xl text-xs max-w-lg mx-auto">
            {error}
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Editing Query Indicator Banner */}
      {editingIndex !== null && (
        <div className="bg-primary/5 border-t border-primary/20 px-6 py-2 flex items-center justify-between text-xs text-primary font-medium">
          <div className="flex items-center gap-2 truncate">
            <Pencil className="w-3.5 h-3.5 shrink-0" />
            <span className="font-bold">Editing Query:</span>
            <span className="text-gray-600 truncate max-w-md italic">"{editingText}"</span>
          </div>
          <button
            onClick={handleCancelEdit}
            className="flex items-center gap-1 text-gray-500 hover:text-rose-600 px-2 py-0.5 rounded-lg hover:bg-white text-xs font-semibold transition-colors"
          >
            <X className="w-3.5 h-3.5" />
            Cancel
          </button>
        </div>
      )}

      {/* Input Form */}
      <form onSubmit={handleSubmit} className="border-t border-gray-100 bg-white px-3 py-3 sm:px-6 sm:py-4 flex gap-2 sm:gap-3 shrink-0">
        <input 
          ref={inputRef}
          type="text" 
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
          placeholder={editingIndex !== null ? "Edit your query and press Send / Enter to re-run analysis..." : "Ask a business query (e.g. 'Summarize total sales by promotion category')"}
          className={`flex-1 px-4 py-3 rounded-2xl bg-secondary/80 border text-sm focus:outline-none placeholder-gray-400 transition-all font-medium ${
            editingIndex !== null 
              ? 'border-primary/50 ring-2 ring-primary/10' 
              : 'border-transparent focus:border-primary/50'
          }`}
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="bg-primary text-white p-3 rounded-2xl shadow-md shadow-primary/20 hover:bg-primary/95 disabled:bg-gray-200 disabled:shadow-none transition-all duration-200 flex items-center justify-center gap-1.5"
          title={editingIndex !== null ? "Submit edited query" : "Send query"}
        >
          {editingIndex !== null ? <Check className="w-5 h-5" /> : <Send className="w-5 h-5" />}
        </button>
      </form>
    </div>
  );
}

export default ChatWindow;
