import { useState, useEffect, useRef } from 'react';
import './App.css';

function App() {
  const [chatHistory, setChatHistory] = useState([]);
  const [isListening, setIsListening] = useState(false);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    if (!('SpeechRecognition' in window || 'webkitSpeechRecognition' in window)) {
      alert('Speech recognition not supported in this browser.');
      return;
    }

    const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setIsListening(false);
      handleSendMessage(transcript);
    };

    recognition.onerror = (event) => {
      console.error('Speech recognition error:', event.error);
      setIsListening(false);
    };

    if (isListening) {
      recognition.start();
    }

    return () => {
      recognition.stop();
    };
  }, [isListening]);

  const handleSendMessage = (message) => {
    if (message.trim()) {
      const userMessage = { sender: 'user', text: message };
      setChatHistory((prev) => [...prev, userMessage]);

      setTimeout(() => {
        const botMessage = { sender: 'bot', text: `You said: ${message}. How can I assist you today?` };
        setChatHistory((prev) => [...prev, botMessage]);
      }, 500);
    }
  };

  // Auto-scroll to the latest message
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory]);

  return (
    <div className="app">
      <div className="chatbot-container">
        <div className="chatbot-header">
          <span>Chat Bot</span>
        </div>
        <div className="chatbot-messages">
          {chatHistory.map((message, index) => (
            <div key={index} className={`message ${message.sender}`}>
              <span>{message.text}</span>
            </div>
          ))}
          <div ref={messagesEndRef} />
        </div>
        <div className="chatbot-input">
          <button
            onClick={() => setIsListening(!isListening)}
            className="voice-btn"
          >
            {isListening ? 'Stop' : '🎙️ Speak'}
          </button>
        </div>
      </div>
    </div>
  );
}

export default App;