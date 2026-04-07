import { useState, useRef, useEffect } from 'react'
import ChatWindow from './components/ChatWindow'
import InputBar from './components/InputBar'
import './index.css'

const THREAD_ID = 'react_session_' + Math.random().toString(36).slice(2)

export default function App() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Hello! I\'m your Academic QA assistant. Ask me anything about the documents in your knowledge base.',
      source: null,
      pages: null,
    }
  ])
  const [loading, setLoading] = useState(false)

  const sendMessage = async (text) => {
    if (!text.trim() || loading) return

    const userMsg = { role: 'user', content: text, source: null, pages: null }
    setMessages(prev => [...prev, userMsg])
    setLoading(true)

    try {
      const res = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: text, thread_id: THREAD_ID }),
      })
      if (!res.ok) throw new Error(`Server error: ${res.status}`)
      const data = await res.json()
      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: data.answer,
          source: data.source_document,
          pages: data.page_numbers,
        }
      ])
    } catch (err) {
      setMessages(prev => [
        ...prev,
        { role: 'assistant', content: `⚠️ Error: ${err.message}`, source: null, pages: null }
      ])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="header-inner">
          <div className="logo">
            <span className="logo-icon">⚡</span>
            <span className="logo-text">Academic <span className="logo-accent">QA</span></span>
          </div>
          <div className="header-badge">RAG · Powered by Groq</div>
        </div>
      </header>
      <main className="chat-main">
        <ChatWindow messages={messages} loading={loading} />
        <InputBar onSend={sendMessage} loading={loading} />
      </main>
    </div>
  )
}
