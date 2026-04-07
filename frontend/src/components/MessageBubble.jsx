import SourceCard from './SourceCard'

export default function MessageBubble({ message }) {
  const isUser = message.role === 'user'

  return (
    <div className={`message-row ${isUser ? 'user-row' : 'assistant-row'}`}>
      {!isUser && (
        <div className="avatar assistant-avatar">
          <span>⚡</span>
        </div>
      )}
      <div className={`bubble ${isUser ? 'user-bubble' : 'assistant-bubble'}`}>
        <p className="bubble-text">{message.content}</p>
        {!isUser && message.source && (
          <SourceCard source={message.source} pages={message.pages} />
        )}
      </div>
      {isUser && (
        <div className="avatar user-avatar">
          <span>U</span>
        </div>
      )}
    </div>
  )
}
