import React, { useState, useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import { Send, Download, Sparkles, BrainCircuit, User } from 'lucide-react';
import axios from 'axios';
import Charts from './Charts';
import { API_BASE_URL } from '../api/config';

function ChatWindow({ sessionId, onSessionCreated, refreshHistory }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  const messagesEndRef = useRef(null);

  // Scroll to bottom helper
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  // Load history when session changes
  useEffect(() => {
    if (!sessionId) {
      setMessages([]);
      return;
    }
    
    const fetchHistory = async () => {
      try {
        setLoading(true);
        setError(null);
        const response = await axios.get(`${API_BASE_URL}/api/chat/history/${sessionId}`);
        setMessages(response.data);
      } catch (err) {
        setError("Could not load chat history. Ensure the server is online.");
      } finally {
        setLoading(false);
      }
    };
    
    fetchHistory();
  }, [sessionId]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.strip ? !input.trim() : !input.trim()) return;

    const userMessage = input.trim();
    setInput("");
    setError(null);
    setLoading(true);

    // Append user message locally immediately
    setMessages(prev => [...prev, { role: 'user', content: userMessage, timestamp: new Date().toISOString() }]);

    try {
      const response = await axios.post(`${API_BASE_URL}/api/chat`, {
        message: userMessage,
        session_id: sessionId || null
      });

      const { response: reply, session_id: responseSessionId, charts } = response.data;
      
      // If a new session was created on the backend, propagate up
      if (!sessionId && onSessionCreated) {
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

  const downloadReport = async () => {
    if (!sessionId) return;
    try {
      const response = await axios.get(`${API_BASE_URL}/api/chat/report/${sessionId}`);
      const blob = new Blob([response.data], { type: 'text/markdown;charset=utf-8;' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.setAttribute("href", url);
      link.setAttribute("download", `InsightAI_Report_${sessionId.substring(0, 8)}.md`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    } catch (err) {
      setError("Failed to compile report. Ensure you have an active conversation.");
    }
  };

  return (
    <div className="flex-1 bg-[#FCFCFC] h-[calc(100vh-73px)] flex flex-col justify-between overflow-hidden">
      {/* Top Header */}
      <div className="bg-white border-b border-gray-100 px-6 py-3 flex items-center justify-between shrink-0">
        <div className="flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-primary" />
          <h2 className="text-sm font-bold text-dark">Active Analytics Sandbox</h2>
        </div>
        {sessionId && messages.length > 0 && (
          <button
            onClick={downloadReport}
            className="flex items-center gap-1.5 bg-white border border-gray-200 hover:border-primary/50 text-dark hover:text-primary font-bold text-xs px-3.5 py-1.8 rounded-xl shadow-sm hover:shadow transition-all duration-200"
          >
            <Download className="w-4 h-4" />
            <span>Export Report</span>
          </button>
        )}
      </div>

      {/* Messages Feed */}
      <div className="flex-1 overflow-y-auto px-6 py-8 flex flex-col gap-6">
        {messages.length === 0 ? (
          <div className="flex-1 flex flex-col items-center justify-center text-center max-w-lg mx-auto">
            <div className="bg-primary/5 p-5 rounded-3xl text-primary mb-4 animate-bounce">
              <BrainCircuit className="w-10 h-10" />
            </div>
            <h3 className="text-lg font-bold text-dark mb-1">Hello, I'm InsightAI</h3>
            <p className="text-sm text-gray-400 leading-relaxed mb-6">
              I can analyze structured SQL data (such as sales campaigns, promotions, or inventory) and scan document directories for answers.
            </p>
            <div className="grid grid-cols-2 gap-3 w-full max-w-md">
              <button 
                onClick={() => setInput("Which product lines are performing best in regional sales?")}
                className="bg-white hover:bg-secondary/40 border border-gray-100 hover:border-primary/30 p-3 rounded-2xl text-left text-xs font-semibold text-gray-600 transition-all"
              >
                "Which product lines are performing best?"
              </button>
              <button 
                onClick={() => setInput("Show monthly sales performance of the last category.")}
                className="bg-white hover:bg-secondary/40 border border-gray-100 hover:border-primary/30 p-3 rounded-2xl text-left text-xs font-semibold text-gray-600 transition-all"
              >
                "Show monthly sales performance..."
              </button>
            </div>
          </div>
        ) : (
          messages.map((msg, index) => {
            const isUser = msg.role === 'user';
            return (
              <div 
                key={index}
                className={`flex gap-4 max-w-3xl animate-fade-in ${
                  isUser ? 'self-end flex-row-reverse' : 'self-start'
                }`}
              >
                {/* Avatar */}
                <div className={`w-8 h-8 rounded-full shrink-0 flex items-center justify-center text-white ${
                  isUser ? 'bg-primary shadow shadow-primary/20' : 'bg-dark'
                }`}>
                  {isUser ? <User className="w-4 h-4" /> : <BrainCircuit className="w-4 h-4" />}
                </div>

                {/* Bubble content */}
                <div className="flex flex-col gap-3 max-w-[85%]">
                  <div className={`rounded-3xl p-5 border text-sm leading-relaxed ${
                    isUser 
                      ? 'bg-primary text-white border-transparent shadow shadow-primary/10 rounded-tr-none'
                      : 'bg-white text-dark border-gray-100 shadow-sm rounded-tl-none'
                  }`}>
                    {isUser ? (
                      <p className="whitespace-pre-line font-medium">{msg.content}</p>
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
          <div className="flex gap-4 max-w-md self-start">
            <div className="w-8 h-8 rounded-full bg-dark shrink-0 flex items-center justify-center text-white">
              <BrainCircuit className="w-4 h-4 animate-spin" />
            </div>
            <div className="flex flex-col gap-2">
              <div className="bg-white text-dark border border-gray-100 rounded-3xl rounded-tl-none p-5 shadow-sm">
                <div className="flex gap-1.5 items-center">
                  <div className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                  <div className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                  <div className="w-2 h-2 bg-primary rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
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

      {/* Input Form */}
      <form onSubmit={handleSubmit} className="border-t border-gray-100 bg-white px-6 py-4 flex gap-3 shrink-0">
        <input 
          type="text" 
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
          placeholder="Ask a business query (e.g. 'Summarize total sales by promotion category')"
          className="flex-1 px-4 py-3 rounded-2xl bg-secondary/80 border border-transparent focus:border-primary/50 text-sm focus:outline-none placeholder-gray-400 transition-all font-medium"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="bg-primary text-white p-3 rounded-2xl shadow-md shadow-primary/20 hover:bg-primary/95 disabled:bg-gray-200 disabled:shadow-none transition-all duration-200"
        >
          <Send className="w-5 h-5" />
        </button>
      </form>
    </div>
  );
}

export default ChatWindow;
