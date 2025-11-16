/**
 * Document upload component.
 */

import React, { useState } from 'react'
import { useForm } from 'react-hook-form'
import { documentsAPI } from '../services/api'
import './DocumentUpload.css'

function DocumentUpload({ onSuccess }) {
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')
  const { register, handleSubmit, formState: { errors } } = useForm()

  const onSubmit = async (data) => {
    if (!file) {
      setError('Please select a file')
      return
    }

    setUploading(true)
    setError('')

    const formData = new FormData()
    formData.append('file', file)
    formData.append('title', data.title)
    if (data.author) formData.append('author', data.author)
    if (data.source) formData.append('source', data.source)
    if (data.historical_date) formData.append('historical_date', data.historical_date)
    formData.append('language', data.language || 'it')

    try {
      await documentsAPI.upload(formData)
      onSuccess()
    } catch (err) {
      setError(err.response?.data?.detail || 'Upload failed')
    } finally {
      setUploading(false)
    }
  }

  return (
    <div className="document-upload card">
      <h2>Upload Document</h2>
      {error && <div className="error">{error}</div>}

      <form onSubmit={handleSubmit(onSubmit)}>
        <div className="form-group">
          <label>File *</label>
          <input
            type="file"
            accept=".pdf,.txt,.doc,.docx"
            onChange={(e) => setFile(e.target.files[0])}
            className="input"
          />
          <small>Supported: PDF, TXT, DOC, DOCX (max 10MB)</small>
        </div>

        <div className="form-group">
          <label>Title *</label>
          <input
            type="text"
            className="input"
            {...register('title', { required: 'Title is required' })}
          />
          {errors.title && <span className="error-text">{errors.title.message}</span>}
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Author</label>
            <input type="text" className="input" {...register('author')} />
          </div>

          <div className="form-group">
            <label>Source</label>
            <input type="text" className="input" {...register('source')} />
          </div>
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Historical Period/Date</label>
            <input
              type="text"
              className="input"
              placeholder="e.g., 1789, 1914-1918, 15th century"
              {...register('historical_date')}
            />
          </div>

          <div className="form-group">
            <label>Language</label>
            <select className="input" {...register('language')}>
              <option value="it">Italian</option>
              <option value="en">English</option>
              <option value="fr">French</option>
              <option value="de">German</option>
              <option value="es">Spanish</option>
            </select>
          </div>
        </div>

        <button
          type="submit"
          className="btn btn-primary"
          disabled={uploading}
        >
          {uploading ? 'Uploading...' : 'Upload Document'}
        </button>
      </form>
    </div>
  )
}

export default DocumentUpload
