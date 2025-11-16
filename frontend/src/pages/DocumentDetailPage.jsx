/**
 * Document detail page with full content and analysis.
 */

import React, { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation } from '@tanstack/react-query'
import { documentsAPI } from '../services/api'
import './DocumentDetailPage.css'

function DocumentDetailPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [analyzing, setAnalyzing] = useState(false)

  const { data: document, isLoading, refetch } = useQuery({
    queryKey: ['document', id],
    queryFn: () => documentsAPI.getById(id).then((res) => res.data),
  })

  const analyzeMutation = useMutation({
    mutationFn: () => documentsAPI.analyze(id),
    onSuccess: () => {
      setAnalyzing(false)
      refetch()
    },
  })

  const handleAnalyze = () => {
    setAnalyzing(true)
    analyzeMutation.mutate()
  }

  const handleDelete = async () => {
    if (window.confirm('Are you sure you want to delete this document?')) {
      try {
        await documentsAPI.delete(id)
        navigate('/documents')
      } catch (err) {
        alert('Failed to delete document')
      }
    }
  }

  if (isLoading) {
    return <div className="loading">Loading document...</div>
  }

  if (!document) {
    return <div className="error">Document not found</div>
  }

  return (
    <div className="container document-detail-page">
      <div className="page-header">
        <div>
          <h1>{document.title}</h1>
          {document.author && <p className="author">By {document.author}</p>}
        </div>
        <div className="actions">
          <button
            className="btn btn-primary"
            onClick={handleAnalyze}
            disabled={analyzing}
          >
            {analyzing ? 'Analyzing...' : 'Analyze with AI'}
          </button>
          <button className="btn btn-danger" onClick={handleDelete}>
            Delete
          </button>
        </div>
      </div>

      <div className="document-metadata card">
        <h3>Metadata</h3>
        <div className="metadata-grid">
          {document.source && (
            <div className="metadata-item">
              <strong>Source:</strong> {document.source}
            </div>
          )}
          {document.historical_date && (
            <div className="metadata-item">
              <strong>Period:</strong> {document.historical_date}
            </div>
          )}
          <div className="metadata-item">
            <strong>Language:</strong> {document.language}
          </div>
          <div className="metadata-item">
            <strong>Uploaded:</strong>{' '}
            {new Date(document.upload_date).toLocaleDateString()}
          </div>
        </div>
      </div>

      {document.summary && (
        <div className="document-summary card">
          <h3>AI Summary</h3>
          <p>{document.summary}</p>
        </div>
      )}

      {document.entities && document.entities.length > 0 && (
        <div className="document-entities card">
          <h3>Extracted Entities</h3>
          <div className="entities-grid">
            {document.entities.map((entity) => (
              <div key={entity.id} className="entity-badge">
                <span className={`entity-type ${entity.entity_type}`}>
                  {entity.entity_type}
                </span>
                <span className="entity-name">{entity.name}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {document.events && document.events.length > 0 && (
        <div className="document-events card">
          <h3>Historical Events</h3>
          {document.events.map((event) => (
            <div key={event.id} className="event-item">
              <h4>{event.title}</h4>
              {event.date && <p className="event-date">Date: {event.date}</p>}
              {event.location && (
                <p className="event-location">Location: {event.location}</p>
              )}
              {event.description && (
                <p className="event-description">{event.description}</p>
              )}
            </div>
          ))}
        </div>
      )}

      <div className="document-content card">
        <h3>Full Content</h3>
        <div className="content-text">{document.content}</div>
      </div>
    </div>
  )
}

export default DocumentDetailPage
