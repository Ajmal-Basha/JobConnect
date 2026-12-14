import { useEffect, useState } from 'react'
import {
  clearTokens,
  deleteResume,
  downloadResume,
  getCandidateProfile,
  getCandidateResumes,
  getCurrentUser,
  getStoredTokens,
  loginCandidate,
  registerCandidate,
  saveTokens,
  setDefaultResume,
  updateCandidateProfile,
  uploadCandidateResume,
} from './api'
import './App.css'

function AuthPanel({ onAuthenticated }) {
  const [mode, setMode] = useState('login')
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setNotice('')

    try {
      if (mode === 'login') {
        const result = await loginCandidate(email, password)
        const tokens = {
          access_token: result.access_token,
          refresh_token: result.refresh_token,
        }
        saveTokens(tokens)
        onAuthenticated(tokens)
      } else {
        await registerCandidate(fullName, email, password)
        setNotice(
          'Account created. Check your email to verify it before signing in.',
        )
        setMode('login')
      }
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <main className="auth-page">
      <section className="brand-panel">
        <p className="eyebrow">JobConnect</p>
        <h1>Build a profile that opens doors.</h1>
        <p>
          Manage your professional details and keep your best resume ready for
          every opportunity.
        </p>
      </section>

      <section className="auth-card">
        <div className="auth-tabs">
          <button
            className={mode === 'login' ? 'active' : ''}
            onClick={() => setMode('login')}
            type="button"
          >
            Sign in
          </button>
          <button
            className={mode === 'register' ? 'active' : ''}
            onClick={() => setMode('register')}
            type="button"
          >
            Create account
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          {mode === 'register' && (
            <label>
              Full name
              <input
                value={fullName}
                onChange={(event) => setFullName(event.target.value)}
                minLength="2"
                required
              />
            </label>
          )}
          <label>
            Email
            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
          </label>
          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              minLength={mode === 'register' ? 12 : 1}
              required
            />
          </label>
          {error && <p className="form-error">{error}</p>}
          {notice && <p className="form-notice">{notice}</p>}
          <button className="primary-button" disabled={busy}>
            {busy
              ? 'Please wait...'
              : mode === 'login'
                ? 'Sign in'
                : 'Create candidate account'}
          </button>
        </form>
      </section>
    </main>
  )
}

function ProfileForm({ profile, tokens, onUpdated }) {
  const [form, setForm] = useState({
    headline: profile.headline || '',
    date_of_birth: profile.date_of_birth || '',
    location: profile.location || '',
    bio: profile.bio || '',
    linkedin_url: profile.linkedin_url || '',
    github_url: profile.github_url || '',
    portfolio_url: profile.portfolio_url || '',
    total_experience: profile.total_experience || '0',
  })
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  function updateField(event) {
    setForm((current) => ({
      ...current,
      [event.target.name]: event.target.value,
    }))
  }

  async function handleSubmit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')

    const payload = Object.fromEntries(
      Object.entries(form).map(([key, value]) => [
        key,
        value === '' ? null : value,
      ]),
    )

    try {
      const result = await updateCandidateProfile(payload, tokens)
      onUpdated(result.data)
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form className="profile-form" onSubmit={handleSubmit}>
      <div className="field-grid">
        <label>
          Professional headline
          <input
            name="headline"
            value={form.headline}
            onChange={updateField}
            maxLength="255"
          />
        </label>
        <label>
          Location
          <input
            name="location"
            value={form.location}
            onChange={updateField}
            maxLength="255"
          />
        </label>
        <label>
          Date of birth
          <input
            name="date_of_birth"
            type="date"
            value={form.date_of_birth}
            onChange={updateField}
          />
        </label>
        <label>
          Total experience (years)
          <input
            name="total_experience"
            type="number"
            min="0"
            max="999.9"
            step="0.1"
            value={form.total_experience}
            onChange={updateField}
          />
        </label>
      </div>
      <label>
        Professional summary
        <textarea
          name="bio"
          value={form.bio}
          onChange={updateField}
          maxLength="5000"
          rows="5"
        />
      </label>
      <div className="field-grid">
        <label>
          LinkedIn URL
          <input
            name="linkedin_url"
            type="url"
            value={form.linkedin_url}
            onChange={updateField}
          />
        </label>
        <label>
          GitHub URL
          <input
            name="github_url"
            type="url"
            value={form.github_url}
            onChange={updateField}
          />
        </label>
        <label>
          Portfolio URL
          <input
            name="portfolio_url"
            type="url"
            value={form.portfolio_url}
            onChange={updateField}
          />
        </label>
      </div>
      {error && <p className="form-error">{error}</p>}
      <button className="primary-button" disabled={busy}>
        {busy ? 'Saving...' : 'Save profile'}
      </button>
    </form>
  )
}

function ResumeManager({ resumes, tokens, onChanged }) {
  const [file, setFile] = useState(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function upload(event) {
    event.preventDefault()
    if (!file) return

    setBusy(true)
    setError('')
    try {
      await uploadCandidateResume(file, tokens)
      setFile(null)
      onChanged()
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setBusy(false)
    }
  }

  async function makeDefault(resumeId) {
    setError('')
    try {
      await setDefaultResume(resumeId, tokens)
      onChanged()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function remove(resumeId) {
    setError('')
    try {
      await deleteResume(resumeId, tokens)
      onChanged()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function openDownload(resumeId, fileName) {
    setError('')
    try {
      const blob = await downloadResume(resumeId, tokens)
      const url = URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = fileName
      link.click()
      URL.revokeObjectURL(url)
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Resume library</p>
          <h2>Keep your documents ready</h2>
        </div>
        <form className="upload-form" onSubmit={upload}>
          <input
            type="file"
            accept=".pdf,.doc,.docx"
            onChange={(event) => setFile(event.target.files?.[0] || null)}
          />
          <button className="secondary-button" disabled={!file || busy}>
            {busy ? 'Uploading...' : 'Upload resume'}
          </button>
        </form>
      </div>

      {error && <p className="form-error">{error}</p>}
      {resumes.length === 0 ? (
        <p className="empty-state">Upload your first resume to get started.</p>
      ) : (
        <div className="resume-list">
          {resumes.map((resume) => (
            <article className="resume-row" key={resume.id}>
              <div>
                <strong>{resume.file_name}</strong>
                <span>
                  {(resume.file_size / 1024).toFixed(1)} KB
                  {resume.is_default ? ' · Default resume' : ''}
                </span>
              </div>
              <div className="resume-actions">
                <button
                  type="button"
                  onClick={() =>
                    openDownload(resume.id, resume.file_name)
                  }
                >
                  Download
                </button>
                {!resume.is_default && (
                  <button
                    type="button"
                    onClick={() => makeDefault(resume.id)}
                  >
                    Make default
                  </button>
                )}
                <button
                  className="danger-button"
                  type="button"
                  onClick={() => remove(resume.id)}
                >
                  Delete
                </button>
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  )
}

function CandidateDashboard({ tokens, onLogout }) {
  const [user, setUser] = useState(null)
  const [profile, setProfile] = useState(null)
  const [resumes, setResumes] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    Promise.all([
      getCurrentUser(tokens),
      getCandidateProfile(tokens),
      getCandidateResumes(tokens),
    ])
      .then(([userResult, profileResult, resumeResult]) => {
        if (!active) return
        setUser(userResult)
        setProfile(profileResult.data)
        setResumes(resumeResult.data)
        setError('')
      })
      .catch((requestError) => {
        if (active) setError(requestError.message)
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [tokens])

  async function refreshResumes() {
    try {
      const result = await getCandidateResumes(tokens)
      setResumes(result.data)
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  if (loading) {
    return <main className="loading-page">Loading candidate workspace...</main>
  }

  if (error && !profile) {
    return (
      <main className="loading-page">
        <p className="form-error">{error}</p>
        <button className="primary-button" onClick={onLogout}>
          Return to sign in
        </button>
      </main>
    )
  }

  return (
    <main className="dashboard">
      <header className="dashboard-header">
        <div>
          <p className="eyebrow">Candidate workspace</p>
          <h1>Welcome, {user?.full_name}</h1>
          <p>{user?.email}</p>
        </div>
        <button className="secondary-button" onClick={onLogout}>
          Sign out
        </button>
      </header>

      {error && <p className="form-error">{error}</p>}

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Your profile</p>
            <h2>Professional information</h2>
          </div>
        </div>
        <ProfileForm
          key={profile.updated_at}
          profile={profile}
          tokens={tokens}
          onUpdated={setProfile}
        />
      </section>

      <ResumeManager
        resumes={resumes}
        tokens={tokens}
        onChanged={refreshResumes}
      />
    </main>
  )
}

function App() {
  const [tokens, setTokens] = useState(getStoredTokens)

  function handleLogout() {
    clearTokens()
    setTokens(null)
  }

  if (!tokens) {
    return <AuthPanel onAuthenticated={setTokens} />
  }

  return (
    <CandidateDashboard tokens={tokens} onLogout={handleLogout} />
  )
}

export default App
