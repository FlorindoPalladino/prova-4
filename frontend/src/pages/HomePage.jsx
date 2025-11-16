/**
 * Home page with dashboard overview.
 */

import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { documentsAPI, entitiesAPI } from '../services/api'
import Dashboard from '../components/Dashboard'
import './HomePage.css'

function HomePage() {
  const { data: docStats, isLoading: docLoading } = useQuery({
    queryKey: ['documentStats'],
    queryFn: () => documentsAPI.getStats().then((res) => res.data),
  })

  const { data: entityStats, isLoading: entityLoading } = useQuery({
    queryKey: ['entityStats'],
    queryFn: () => entitiesAPI.getStats().then((res) => res.data),
  })

  const { data: recentDocs, isLoading: docsLoading } = useQuery({
    queryKey: ['recentDocuments'],
    queryFn: () => documentsAPI.getAll({ limit: 5 }).then((res) => res.data),
  })

  if (docLoading || entityLoading || docsLoading) {
    return <div className="loading">Loading dashboard...</div>
  }

  return (
    <div className="container home-page">
      <h1>Dashboard</h1>
      <p className="subtitle">Historical Documents Analysis Platform</p>

      <Dashboard documentStats={docStats} entityStats={entityStats} />

      <div className="recent-documents">
        <h2>Recent Documents</h2>
        {recentDocs && recentDocs.length > 0 ? (
          <div className="document-grid">
            {recentDocs.map((doc) => (
              <Link
                key={doc.id}
                to={`/documents/${doc.id}`}
                className="document-card card"
              >
                <h3>{doc.title}</h3>
                {doc.author && <p className="author">By {doc.author}</p>}
                {doc.historical_date && (
                  <p className="date">Period: {doc.historical_date}</p>
                )}
                {doc.summary && (
                  <p className="summary">
                    {doc.summary.substring(0, 150)}...
                  </p>
                )}
              </Link>
            ))}
          </div>
        ) : (
          <p>No documents yet. Upload your first document!</p>
        )}
      </div>

      <div className="quick-actions">
        <Link to="/documents" className="btn btn-primary">
          Browse All Documents
        </Link>
        <Link to="/chat" className="btn btn-secondary">
          Ask AI Assistant
        </Link>
      </div>
    </div>
  )
}

export default HomePage
