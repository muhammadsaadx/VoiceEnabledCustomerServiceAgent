import { useState, useEffect, useRef } from 'react';
import './App.css';

function App() {
  const [chatHistory, setChatHistory] = useState([]);
  const [isRecording, setIsRecording] = useState(false);
  const [inputMode, setInputMode] = useState('voice');
  const [textInput, setTextInput] = useState('');
  const messagesEndRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const [conversationState, setConversationState] = useState({ intent: null, orderNumber: null, reason: null });

  const handleToggleRecording = async () => {
    if (!isRecording) {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const mediaRecorder = new MediaRecorder(stream);
        mediaRecorderRef.current = mediaRecorder;
        audioChunksRef.current = [];
        mediaRecorder.ondataavailable = (event) => {
          audioChunksRef.current.push(event.data);
        };
        mediaRecorder.onstop = async () => {
          const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
          await sendAudioToBackend(audioBlob);
        };
        mediaRecorder.start();
        setIsRecording(true);
      } catch (error) {
        console.error('Error accessing microphone:', error);
        const botMessage = { sender: 'bot', text: 'Error: Could not access microphone.' };
        setChatHistory((prev) => [...prev, botMessage]);
      }
    } else {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  const sendAudioToBackend = async (audioBlob) => {
    const formData = new FormData();
    formData.append('audio', audioBlob, 'recording.webm');

    try {
      const response = await fetch('http://localhost:8000/routes/message', {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        const data = await response.json();
        const transcript = data.message;
        if (transcript.trim()) {
          const userMessage = { sender: 'user', text: transcript };
          setChatHistory((prev) => [...prev, userMessage]);

          const botMessage = { sender: 'bot', text: data.response };
          setChatHistory((prev) => [...prev, botMessage]);

          // Update conversation state based on response
          if (data.intent) {
            setConversationState({
              intent: data.intent,
              orderNumber: data.orderNumber || conversationState.orderNumber,
              reason: data.reason || conversationState.reason,
            });
          }
        } else {
          const botMessage = { sender: 'bot', text: 'No text detected in audio.' };
          setChatHistory((prev) => [...prev, botMessage]);
        }
      } else {
        console.error('Failed to send audio to backend:', response.statusText);
        const botMessage = { sender: 'bot', text: 'Error: Could not process your audio.' };
        setChatHistory((prev) => [...prev, botMessage]);
      }
    } catch (error) {
      console.error('Error:', error);
      const botMessage = { sender: 'bot', text: 'Error: Could not connect to the server.' };
      setChatHistory((prev) => [...prev, botMessage]);
    }
  };

  const handleTextSubmit = async () => {
    if (!textInput.trim()) return;

    const userMessage = { sender: 'user', text: textInput };
    setChatHistory((prev) => [...prev, userMessage]);

    try {
      const response = await fetch('http://localhost:8000/routes/text-message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: textInput, state: conversationState }),
      });

      if (response.ok) {
        const data = await response.json();
        const botMessage = { sender: 'bot', text: data.response };
        setChatHistory((prev) => [...prev, botMessage]);

        // Update conversation state
        if (data.intent) {
          setConversationState({
            intent: data.intent,
            orderNumber: data.orderNumber || conversationState.orderNumber,
            reason: data.reason || conversationState.reason,
          });
        }
      } else {
        const botMessage = { sender: 'bot', text: 'Error: Could not process your request.' };
        setChatHistory((prev) => [...prev, botMessage]);
      }
    } catch (error) {
      console.error('Error:', error);
      const botMessage = { sender: 'bot', text: 'Error: Could not connect to the server.' };
      setChatHistory((prev) => [...prev, botMessage]);
    }

    setTextInput('');
  };

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chatHistory]);

  return (
    <div className="app">
      <div className="chatbot-container">
        <div className="chatbot-header">
          <span>Customer Service Agent</span>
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
          <div className="input-mode-toggle">
            <button
              onClick={() => setInputMode(inputMode === 'voice' ? 'text' : 'voice')}
              className="mode-btn"
            >
              {inputMode === 'voice' ? 'Switch to Text' : 'Switch to Voice'}
            </button>
          </div>
          {inputMode === 'voice' ? (
            <button
              onClick={handleToggleRecording}
              className="voice-btn"
            >
              {isRecording ? 'Stop' : '🎙️ Speak'}
            </button>
          ) : (
            <div className="text-input-container">
              <input
                type="text"
                value={textInput}
                onChange={(e) => setTextInput(e.target.value)}
                placeholder="Type your message..."
                onKeyPress={(e) => e.key === 'Enter' && handleTextSubmit()}
              />
              <button onClick={handleTextSubmit}>Send</button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;