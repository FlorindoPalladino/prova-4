/**
 * Login page component.
 */

import React, { useState } from 'react'
import { useForm } from 'react-hook-form'
import { authAPI } from '../services/api'
import './LoginPage.css'

function LoginPage({ onLogin }) {
  const [isRegistering, setIsRegistering] = useState(false)
  const [error, setError] = useState('')
  const { register, handleSubmit, formState: { errors } } = useForm()

  const onSubmit = async (data) => {
    setError('')
    try {
      if (isRegistering) {
        await authAPI.register(data)
        setIsRegistering(false)
        setError('')
        alert('Registration successful! Please login.')
      } else {
        const formData = new URLSearchParams()
        formData.append('username', data.username)
        formData.append('password', data.password)

        const response = await authAPI.login(formData)
        localStorage.setItem('token', response.data.access_token)
        onLogin()
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred')
    }
  }

  return (
    <div className="login-page">
      <div className="login-container">
        <div className="login-card card">
          <h2>{isRegistering ? 'Register' : 'Login'}</h2>
          <p className="subtitle">Historical Documents Platform</p>

          {error && <div className="error">{error}</div>}

          <form onSubmit={handleSubmit(onSubmit)}>
            {isRegistering && (
              <div className="form-group">
                <label>Email</label>
                <input
                  type="email"
                  className="input"
                  {...register('email', { required: 'Email is required' })}
                />
                {errors.email && (
                  <span className="error-text">{errors.email.message}</span>
                )}
              </div>
            )}

            <div className="form-group">
              <label>Username</label>
              <input
                type="text"
                className="input"
                {...register('username', { required: 'Username is required' })}
              />
              {errors.username && (
                <span className="error-text">{errors.username.message}</span>
              )}
            </div>

            <div className="form-group">
              <label>Password</label>
              <input
                type="password"
                className="input"
                {...register('password', {
                  required: 'Password is required',
                  minLength: { value: 8, message: 'Password must be at least 8 characters' },
                })}
              />
              {errors.password && (
                <span className="error-text">{errors.password.message}</span>
              )}
            </div>

            <button type="submit" className="btn btn-primary btn-block">
              {isRegistering ? 'Register' : 'Login'}
            </button>
          </form>

          <div className="toggle-form">
            <button
              type="button"
              className="link-button"
              onClick={() => {
                setIsRegistering(!isRegistering)
                setError('')
              }}
            >
              {isRegistering
                ? 'Already have an account? Login'
                : "Don't have an account? Register"}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default LoginPage
