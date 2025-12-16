import React, { useState, useRef, useEffect } from 'react';
import clsx from 'clsx';
import styles from './RagChatbot.module.css';

type Message = {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: Date;
};

const RagChatbot: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      content: 'Hello! I\'m your AI assistant for AI-Robot Brain Development. How can I help you today?',
      role: 'assistant',
      timestamp: new Date(),
    }
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputValue.trim() || isLoading) return;

    // Add user message
    const userMessage: Message = {
      id: Date.now().toString(),
      content: inputValue,
      role: 'user',
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    // Simulate AI response (in a real implementation, this would call the RAG system)
    setTimeout(() => {
      const responses = [
        "Based on the AI-Robot Brain Development documentation, the VSLAM agent processes visual-inertial data from RealSense sensors to enable robot localization and mapping.",
        "For edge deployment on Jetson Orin Nano, ensure you have CUDA 11.8+ and the proper Isaac ROS packages installed.",
        "The Claude Code Agent framework provides a modular architecture for developing AI-powered robotic agents that can process sensor data and control actuators.",
        "To integrate ROS 2 with Isaac Sim, configure the ROS 2 bridge to enable real-time communication between the simulation and your AI agents.",
        "The manipulation agent skill controls robotic actuators for complex physical tasks like grasping and object manipulation with 95% success rate."
      ];

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: responses[Math.floor(Math.random() * responses.length)],
        role: 'assistant',
        timestamp: new Date(),
      };

      setMessages(prev => [...prev, assistantMessage]);
      setIsLoading(false);
    }, 1000);
  };

  const toggleChatbot = () => {
    setIsOpen(!isOpen);
  };

  return (
    <>
      {/* Chatbot button */}
      <button
        className={clsx(styles.chatbotButton, {
          [styles.chatbotButtonOpen]: isOpen,
        })}
        onClick={toggleChatbot}
        aria-label={isOpen ? 'Close chatbot' : 'Open chatbot'}
      >
        <div className={styles.chatbotIcon}>🤖</div>
        {isOpen ? 'Close' : 'AI Assistant'}
      </button>

      {/* Chatbot panel */}
      {isOpen && (
        <div className={styles.chatbotPanel}>
          <div className={styles.chatbotHeader}>
            <div className={styles.chatbotTitle}>
              <span className={styles.chatbotIcon}>🤖</span>
              AI-Robot Assistant
            </div>
            <button
              className={styles.closeButton}
              onClick={toggleChatbot}
              aria-label="Close chatbot"
            >
              ×
            </button>
          </div>

          <div className={styles.chatbotMessages}>
            {messages.map((message) => (
              <div
                key={message.id}
                className={clsx(
                  styles.message,
                  styles[`message--${message.role}`]
                )}
              >
                <div className={styles.messageContent}>
                  {message.content}
                </div>
                <div className={styles.messageTimestamp}>
                  {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </div>
              </div>
            ))}
            {isLoading && (
              <div className={clsx(styles.message, styles['message--assistant'])}>
                <div className={styles.messageContent}>
                  <div className={styles.typingIndicator}>
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <form onSubmit={handleSendMessage} className={styles.chatbotInputForm}>
            <input
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder="Ask about AI-Robot development..."
              className={styles.chatbotInput}
              disabled={isLoading}
            />
            <button
              type="submit"
              className={styles.sendButton}
              disabled={!inputValue.trim() || isLoading}
            >
              Send
            </button>
          </form>
        </div>
      )}
    </>
  );
};

export default RagChatbot;