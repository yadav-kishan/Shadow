import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import { FiArrowUp } from 'react-icons/fi';
import robotAvatar from './assets/robot-avatar.png'; // Import the robot image

function App() {
  // --- State Management (This all stays the same) ---
  const [persona] = useState({
    name: "User",
    style: "Direct and to the point.",
    beliefs: "Believes in clear communication."
  });
  const [messages, setMessages] = useState([]);
  const [userInput, setUserInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const chatEndRef = useRef(null);

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(scrollToBottom, [messages]);

  // --- Function to Handle Sending Messages (This all stays the same) ---
  const handleSendMessage = async (e) => {
    e.preventDefault();
    if (!userInput.trim() || isLoading) return;

    const newUserMessage = { role: 'user', content: userInput };
    const updatedMessages = [...messages, newUserMessage];

    setMessages(updatedMessages);
    setUserInput('');
    setIsLoading(true);

    const requestBody = {
      message_history: updatedMessages,
      persona: persona,
    };

    try {
      const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(requestBody),
      });

      if (!response.ok) throw new Error('Network response was not ok');

      const data = await response.json();
      const assistantMessage = { role: 'assistant', content: data.content };
      setMessages(prevMessages => [...prevMessages, assistantMessage]);
    } catch (error) {
      console.error('Error fetching chat response:', error);
      const errorMessage = { role: 'assistant', content: 'Sorry, an error occurred.' };
      setMessages(prevMessages => [...prevMessages, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  // --- JSX for the NEW, simplified UI ---
  return (
    <div className="app-container">
      <main className="chat-interface">
        {/* The message list for the conversation */}
        <div className="message-list">
          {messages.length === 0 && (
            <div className="welcome-screen">
              <img src={robotAvatar} alt="Shadow Avatar" className="robot-avatar" />
              <h1>Hi, I am Shadow!</h1>
            </div>
          )}
          {messages.map((msg, index) => (
            <div key={index} className={`message ${msg.role}`}>
              <p>{msg.content}</p>
            </div>
          ))}
          {isLoading && <div className="message assistant"><p><i>thinking...</i></p></div>}
          <div ref={chatEndRef} />
        </div>

        {/* The input form at the bottom */}
        <form className="chat-input-wrapper" onSubmit={handleSendMessage}>
          <div className="chat-input-container">
            <input
              type="text"
              placeholder="Ask anything..."
              value={userInput}
              onChange={(e) => setUserInput(e.target.value)}
              disabled={isLoading}
            />
            <button type="submit" className="send-button" disabled={isLoading}>
              <FiArrowUp size={20} />
            </button>
          </div>
        </form>
      </main>
    </div>
  );
}

export default App;