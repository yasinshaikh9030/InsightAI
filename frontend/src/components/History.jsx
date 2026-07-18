import React from 'react';
import { MessageSquare, Trash2, PlusCircle, Calendar } from 'lucide-react';

function History({ sessions, currentSessionId, onSelectSession, onDeleteSession, onNewChat }) {
  
  const formatDate = (isoString) => {
    try {
      const dt = new Date(isoString);
      return dt.toLocaleDateString(undefined, { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
    } catch (e) {
      return isoString;
    }
  };

  return (
    <div className="w-80 border-l border-gray-100 bg-white h-[calc(100vh-73px)] flex flex-col justify-between p-4 shrink-0">
      <div className="flex flex-col gap-4 overflow-hidden h-full">
        {/* New Conversation Button */}
        <button
          onClick={onNewChat}
          className="flex items-center justify-center gap-2 w-full py-3 rounded-2xl bg-primary text-white font-bold text-sm shadow-md shadow-primary/20 hover:bg-primary/95 transition-all duration-200"
        >
          <PlusCircle className="w-5 h-5" />
          <span>New Chat</span>
        </button>

        <div className="flex flex-col gap-1 overflow-y-auto pr-1 flex-1">
          <p className="text-xxs font-bold text-gray-400 px-3 uppercase tracking-wider mb-2">History Sessions</p>
          
          {sessions.length === 0 ? (
            <div className="text-center py-10 text-gray-400 text-xs">
              No conversations found.
            </div>
          ) : (
            sessions.map((session) => {
              const isActive = session.session_id === currentSessionId;
              return (
                <div
                  key={session.session_id}
                  className={`group flex items-center justify-between p-3 rounded-xl cursor-pointer transition-all duration-200 ${
                    isActive 
                      ? 'bg-secondary border border-gray-100' 
                      : 'hover:bg-secondary/50'
                  }`}
                  onClick={() => onSelectSession(session.session_id)}
                >
                  <div className="flex gap-2.5 items-start overflow-hidden">
                    <MessageSquare className={`w-4 h-4 shrink-0 mt-0.5 ${isActive ? 'text-primary' : 'text-gray-400'}`} />
                    <div className="overflow-hidden">
                      <h4 className="text-xs font-semibold text-dark truncate pr-2 leading-snug">
                        {session.title || "Conversation"}
                      </h4>
                      <span className="text-[10px] text-gray-400 flex items-center gap-1 mt-1">
                        <Calendar className="w-3 h-3" />
                        {formatDate(session.created_at)}
                      </span>
                    </div>
                  </div>
                  
                  {/* Delete Button */}
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onDeleteSession(session.session_id);
                    }}
                    className="text-gray-400 hover:text-rose-600 p-1.5 rounded-lg hover:bg-white border border-transparent hover:border-gray-100 opacity-0 group-hover:opacity-100 transition-opacity"
                    title="Delete Chat"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
}

export default History;
