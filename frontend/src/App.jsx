import { useState, useEffect, useRef } from 'react';
import './App.css';

function App() {
  const [chatHistory, setChatHistory] = useState([]);
  const [isRecording, setIsRecording] = useState(false);
  const messagesEndRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);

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

          const botMessage = { sender: 'bot', text: `You said: ${transcript}` };
          setChatHistory((prev) => [...prev, botMessage]);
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
            onClick={handleToggleRecording}
            className="voice-btn"
          >
            {isRecording ? 'Stop' : '🎙️ Speak'}
          </button>
        </div>
      </div>
    </div>
  );
}

export default App;