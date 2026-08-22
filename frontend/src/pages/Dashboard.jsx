import React, { useState, useEffect } from 'react';
import ChatWindow from '../components/ChatWindow';
import History from '../components/History';
import axios from 'axios';
import { API_BASE_URL } from '../api/config';

function Dashboard() {
  const [sessions, setSessions] = useState([]);
  const [currentSessionId, setCurrentSessionId] = useState(null);

  const fetchSessions = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/api/chat/sessions`);
      setSessions(response.data);
    } catch (err) {
      console.error("Failed to load chat sessions:", err);
    }
  };

  useEffect(() => {
    fetchSessions();
  }, []);

  const handleSelectSession = (sessionId) => {
    setCurrentSessionId(sessionId);
  };

  const handleDeleteSession = async (sessionId) => {
    try {
      await axios.delete(`${API_BASE_URL}/api/chat/history/${sessionId}`);
      if (currentSessionId === sessionId) {
        setCurrentSessionId(null);
      }
      fetchSessions();
    } catch (err) {
      console.error("Failed to delete session:", err);
    }
  };

  const handleNewChat = () => {
    setCurrentSessionId(null);
  };

  const handleSessionCreated = (sessionId) => {
    setCurrentSessionId(sessionId);
  };

  return (
    <div className="flex-1 flex overflow-hidden">
      {/* Centered Chat Workspace */}
      <ChatWindow 
        sessionId={currentSessionId}
        onSessionCreated={handleSessionCreated}
        refreshHistory={fetchSessions}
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
