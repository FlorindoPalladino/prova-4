/**
 * Chat page for AI-powered Q&A about documents.
 */

import React, { useState } from 'react'
import { useForm } from 'react-hook-form'
import { chatAPI } from '../services/api'
import './ChatPage.css'

function ChatPage() {
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const { register, handleSubmit, reset, formState: { errors } } = useForm()

  const onSubmit = async (data) => {
    const userMessage = {
      role: 'user',
      content: data.question,
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])
    setLoading(true)
    reset()

    try {
      const response = await chatAPI.sendMessage({
        question: data.question,
        document_id: data.document_id || null,
        context_limit: 5,
      })

      const aiMessage = {
        role: 'assistant',
        content: response.data.answer,
        sources: response.data.sources,
        timestamp: new Date(),
      }

      setMessages((prev) => [...prev, aiMessage])
    } catch (err) {
      const errorMessage = {
        role: 'error',
        content: err.response?.data?.detail || 'Failed to get response',
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, errorMessage])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container chat-page">
      <h1>AI Assistant</h1>
      <p className="subtitle">Ask questions about your historical documents</p>

      <div className="chat-container card">
        <div className="messages-container">
          {messages.length === 0 ? (
            <div className="welcome-message">
              <h3>Welcome to the AI Assistant</h3>
              <p>Ask me anything about your historical documents!</p>
              <div className="example-questions">
                <p>Example questions:</p>
                <ul>
                  <li>What are the main themes in the documents?</li>
                  <li>Who are the most mentioned people?</li>
                  <li>Tell me about events in the 18th century</li>
                  <li>What documents mention Napoleon?</li>
                </ul>
              </div>
            </div>
          ) : (
            messages.map((msg, idx) => (
              <div key={idx} className={`message ${msg.role}`}>
                <div className="message-header">
                  <strong>{msg.role === 'user' ? 'You' : 'AI Assistant'}</strong>
                  <span className="timestamp">
                    {msg.timestamp.toLocaleTimeString()}
                  </span>
                </div>
                <div className="message-content">{msg.content}</div>
                {msg.sources && msg.sources.length > 0 && (
                  <div className="message-sources">
                    <small>
                      Sources: Documents {msg.sources.join(', ')}
                    </small>
                  </div>
                )}
              </div>
            ))
          )}
          {loading && (
            <div className="message assistant loading-message">
              <div className="message-content">
                <div className="typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            </div>
          )}
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="chat-input-form">
          <div className="input-group">
            <input
              type="text"
              className="input chat-input"
              placeholder="Ask a question..."
              {...register('question', { required: 'Please enter a question' })}
              disabled={loading}
            />
            <button
              type="submit"
              className="btn btn-primary"
              disabled={loading}
            >
              Send
            </button>
          </div>
          {errors.question && (
            <span className="error-text">{errors.question.message}</span>
          )}
        </form>
      </div>
    </div>
  )
}

export default ChatPage
