export default function SourceCard({ source, pages }) {
  const fileName = source ? source.split(/[\\/]/).pop() : 'Unknown'

  return (
    <div className="source-card">
      <div className="source-row">
        <span className="source-icon">📄</span>
        <span className="source-label">Source:</span>
        <span className="source-value">{fileName}</span>
      </div>
      <div className="source-row">
        <span className="source-icon">📑</span>
        <span className="source-label">Pages:</span>
        <span className="source-value">{pages || 'N/A'}</span>
      </div>
    </div>
  )
}
