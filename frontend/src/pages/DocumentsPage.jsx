/**
 * Documents page - list and upload documents.
 */

import React, { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { documentsAPI } from '../services/api'
import DocumentUpload from '../components/DocumentUpload'
import './DocumentsPage.css'

function DocumentsPage() {
  const [showUpload, setShowUpload] = useState(false)
  const [filters, setFilters] = useState({
    source: '',
    historical_period: '',
  })

  const { data: documents, isLoading, refetch } = useQuery({
    queryKey: ['documents', filters],
    queryFn: () => documentsAPI.getAll(filters).then((res) => res.data),
  })

  const handleUploadSuccess = () => {
    setShowUpload(false)
    refetch()
  }

  if (isLoading) {
    return <div className="loading">Loading documents...</div>
  }

  return (
    <div className="container documents-page">
      <div className="page-header">
        <h1>Historical Documents</h1>
        <button
          className="btn btn-primary"
          onClick={() => setShowUpload(!showUpload)}
        >
          {showUpload ? 'Cancel' : 'Upload Document'}
        </button>
      </div>

      {showUpload && (
        <div className="upload-section">
          <DocumentUpload onSuccess={handleUploadSuccess} />
        </div>
      )}

      <div className="filters card">
        <h3>Filters</h3>
        <div className="filter-grid">
          <div className="form-group">
            <label>Source</label>
            <input
              type="text"
              className="input"
              placeholder="Filter by source..."
              value={filters.source}
              onChange={(e) =>
                setFilters({ ...filters, source: e.target.value })
              }
            />
          </div>
          <div className="form-group">
            <label>Historical Period</label>
            <input
              type="text"
              className="input"
              placeholder="Filter by period..."
              value={filters.historical_period}
              onChange={(e) =>
                setFilters({ ...filters, historical_period: e.target.value })
              }
            />
          </div>
        </div>
      </div>

      <div className="documents-list">
        {documents && documents.length > 0 ? (
          documents.map((doc) => (
            <Link
              key={doc.id}
              to={`/documents/${doc.id}`}
              className="document-item card"
            >
              <div className="document-header">
                <h3>{doc.title}</h3>
                <span className="document-id">#{doc.id}</span>
              </div>
              {doc.author && <p className="author">Author: {doc.author}</p>}
              <div className="document-meta">
                {doc.source && (
                  <span className="meta-item">Source: {doc.source}</span>
                )}
                {doc.historical_date && (
                  <span className="meta-item">Period: {doc.historical_date}</span>
                )}
                <span className="meta-item">
                  Uploaded: {new Date(doc.upload_date).toLocaleDateString()}
                </span>
              </div>
              {doc.summary && (
                <p className="summary">{doc.summary.substring(0, 200)}...</p>
              )}
            </Link>
          ))
        ) : (
          <div className="no-documents">
            <p>No documents found.</p>
            <button
              className="btn btn-primary"
              onClick={() => setShowUpload(true)}
            >
              Upload Your First Document
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

export default DocumentsPage
