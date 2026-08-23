import React, { useState, useEffect } from 'react';
import ChatWindow from '../components/ChatWindow';
import History from '../components/History';
import axios from 'axios';
import { API_BASE_URL } from '../api/config';

function Dashboard() {
  const [sessions, setSessions] = useState([]);
  const [currentSessionId, setCurrentSessionId] = useState(null);
  const [initialLoaded, setInitialLoaded] = useState(false);

  const fetchSessions = async (autoSelect = false) => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/chat/sessions`);
      setSessions(response.data);
      if (autoSelect && response.data.length > 0 && currentSessionId === null) {
        // Auto-load the most recent conversation by default
        setCurrentSessionId(response.data[0].session_id);
      }
    } catch (err) {
      console.error("Failed to load chat sessions:", err);
    } finally {
      setInitialLoaded(true);
    }
  };

  useEffect(() => {
    fetchSessions(true);
  }, []);

  const handleSelectSession = (sessionId) => {
    setCurrentSessionId(sessionId);
  };

  const handleDeleteSession = async (sessionId) => {
    try {
      await axios.delete(`${API_BASE_URL}/api/chat/history/${sessionId}`);
      if (currentSessionId === sessionId) {
        const remaining = sessions.filter(s => s.session_id !== sessionId);
        setCurrentSessionId(remaining.length > 0 ? remaining[0].session_id : null);
      }
      fetchSessions(false);
    } catch (err) {
      console.error("Failed to delete session:", err);
    }
  };

  const handleNewChat = () => {
    setCurrentSessionId(null);
  };

  const handleSessionCreated = (sessionId) => {
    setCurrentSessionId(sessionId);
    fetchSessions(false);
  };

  return (
    <div className="flex-1 flex overflow-hidden">
      {/* Centered Chat Workspace */}
      <ChatWindow 
        sessionId={currentSessionId}
        onSessionCreated={handleSessionCreated}
        refreshHistory={() => fetchSessions(false)}
        initialLoaded={initialLoaded}
      />
      
      {/* Session History Sidebar on Right */}
      <History 
        sessions={sessions}
        currentSessionId={currentSessionId}
        onSelectSession={handleSelectSession}
        onDeleteSession={handleDeleteSession}
        onNewChat={handleNewChat}
      />
    </div>
  );
}

export default Dashboard;
