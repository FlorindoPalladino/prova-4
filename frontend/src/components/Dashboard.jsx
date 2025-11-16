/**
 * Dashboard component with statistics and visualizations.
 */

import React from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import './Dashboard.css'

function Dashboard({ documentStats, entityStats }) {
  // Prepare data for charts
  const periodData = Object.entries(documentStats?.documents_by_period || {})
    .map(([period, count]) => ({ period, count }))
    .slice(0, 10)

  const entityTypeData = Object.entries(entityStats?.by_type || {})
    .map(([type, count]) => ({ type, count }))

  return (
    <div className="dashboard">
      <div className="stats-grid">
        <div className="stat-card card">
          <h3>Total Documents</h3>
          <p className="stat-number">{documentStats?.total_documents || 0}</p>
        </div>
        <div className="stat-card card">
          <h3>Total Entities</h3>
          <p className="stat-number">{entityStats?.total_entities || 0}</p>
        </div>
        <div className="stat-card card">
          <h3>Historical Periods</h3>
          <p className="stat-number">
            {Object.keys(documentStats?.documents_by_period || {}).length}
          </p>
        </div>
        <div className="stat-card card">
          <h3>Entity Types</h3>
          <p className="stat-number">
            {Object.keys(entityStats?.by_type || {}).length}
          </p>
        </div>
      </div>

      <div className="charts-grid">
        {periodData.length > 0 && (
          <div className="chart-card card">
            <h3>Documents by Period</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={periodData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="period" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="var(--primary-color)" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}

        {entityTypeData.length > 0 && (
          <div className="chart-card card">
            <h3>Entities by Type</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={entityTypeData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="type" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="var(--success-color)" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      {entityStats?.most_frequent && entityStats.most_frequent.length > 0 && (
        <div className="most-frequent card">
          <h3>Most Frequent Entities</h3>
          <div className="entity-list">
            {entityStats.most_frequent.slice(0, 5).map((entity, idx) => (
              <div key={idx} className="entity-item">
                <span className="entity-name">{entity.name}</span>
                <span className="entity-type">{entity.type}</span>
                <span className="entity-count">{entity.count} occurrences</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default Dashboard
