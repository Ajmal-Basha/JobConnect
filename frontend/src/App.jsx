import { useEffect, useState } from 'react'
import {
  clearTokens,
  deleteResume,
  downloadResume,
  getCandidateProfile,
  getCandidateResumes,
  getCurrentUser,
  getRecruiterCompanies,
  getRecruiterProfile,
  getRecruiterJobs,
  getJobCategories,
  getStoredTokens,
  loginCandidate,
  registerCandidate,
  saveTokens,
  setDefaultResume,
  updateCandidateProfile,
  updateRecruiterProfile,
  uploadCandidateResume,
  createRecruiterCompany,
  createJob,
  submitJob,
  searchJobs,
  applyForJob,
  getMyApplications,
  getSavedJobs,
  saveJob,
  unsaveJob,
  withdrawApplication,
  getCandidateInterviews,
  submitInterviewExperience,
  submitRecruitmentFeedback,
  getRecruiterInterviews,
  updateInterviewStatus,
  getMyNotifications,
  getUnreadNotificationCount,
  markNotificationRead,
  markAllNotificationsRead,
  getAdminOverview,
  getAdminUsers,
  setAdminUserActive,
  getCompaniesForAdmin,
  moderateCompany,
  getPendingJobs,
  reviewJob,
  getReviewsForAdmin,
  moderateReview,
  getInterviewExperiencesForAdmin,
  moderateInterviewExperience,
} from './api'
import './App.css'

function AuthPanel({ onAuthenticated }) {
  const [mode, setMode] = useState('login')
  const [role, setRole] = useState('CANDIDATE')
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
        await registerCandidate(fullName, email, password, role)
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
            <>
              <label>
                Full name
                <input
                  value={fullName}
                  onChange={(event) => setFullName(event.target.value)}
                  minLength="2"
                  required
                />
              </label>
              <label>
                Account type
                <select
                  value={role}
                  onChange={(event) => setRole(event.target.value)}
                >
                  <option value="CANDIDATE">Candidate</option>
                  <option value="RECRUITER">Recruiter</option>
                </select>
              </label>
            </>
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

function NotificationPanel({ tokens }) {
  const [notifications, setNotifications] = useState([])
  const [unreadCount, setUnreadCount] = useState(0)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  async function refresh() {
    const [notificationResult, countResult] = await Promise.all([
      getMyNotifications(tokens),
      getUnreadNotificationCount(tokens),
    ])
    setNotifications(notificationResult.data)
    setUnreadCount(countResult.data.unread_count)
  }

  useEffect(() => {
    let active = true
    Promise.all([
      getMyNotifications(tokens),
      getUnreadNotificationCount(tokens),
    ])
      .then(([notificationResult, countResult]) => {
        if (!active) return
        setNotifications(notificationResult.data)
        setUnreadCount(countResult.data.unread_count)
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

  async function markRead(notificationId) {
    setError('')
    try {
      await markNotificationRead(notificationId, tokens)
      await refresh()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function markAllRead() {
    setError('')
    try {
      await markAllNotificationsRead(tokens)
      await refresh()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  return (
    <section className="panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">Notifications</p>
          <h2>{unreadCount} unread</h2>
        </div>
        {unreadCount > 0 && (
          <button
            className="secondary-button"
            type="button"
            onClick={markAllRead}
          >
            Mark all as read
          </button>
        )}
      </div>
      {error && <p className="form-error">{error}</p>}
      {loading ? (
        <p className="empty-state">Loading notifications...</p>
      ) : notifications.length === 0 ? (
        <p className="empty-state">You have no notifications.</p>
      ) : (
        <div className="resume-list">
          {notifications.map((notification) => (
            <article
              className="resume-row"
              key={notification.id}
              aria-label={notification.is_read ? 'Read notification' : 'Unread notification'}
            >
              <div>
                <strong>
                  {notification.title}
                  {!notification.is_read && ' · New'}
                </strong>
                <span>{notification.message}</span>
                <span>
                  {new Date(notification.created_at).toLocaleString()}
                </span>
              </div>
              {!notification.is_read && (
                <button
                  type="button"
                  onClick={() => markRead(notification.id)}
                >
                  Mark as read
                </button>
              )}
            </article>
          ))}
        </div>
      )}
    </section>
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
  const [jobs, setJobs] = useState([])
  const [applications, setApplications] = useState([])
  const [savedJobs, setSavedJobs] = useState([])
  const [interviews, setInterviews] = useState([])
  const [jobKeyword, setJobKeyword] = useState('')
  const [jobLocation, setJobLocation] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    Promise.all([
      getCurrentUser(tokens),
      getCandidateProfile(tokens),
      getCandidateResumes(tokens),
      searchJobs(),
      getMyApplications(tokens),
      getSavedJobs(tokens),
      getCandidateInterviews(tokens),
    ])
      .then(([
        userResult,
        profileResult,
        resumeResult,
        jobsResult,
        applicationsResult,
        savedJobsResult,
        interviewsResult,
      ]) => {
        if (!active) return
        setUser(userResult)
        setProfile(profileResult.data)
        setResumes(resumeResult.data)
        setJobs(jobsResult.data)
        setApplications(applicationsResult.data)
        setSavedJobs(savedJobsResult.data)
        setInterviews(interviewsResult.data)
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

  async function refreshApplications() {
    const result = await getMyApplications(tokens)
    setApplications(result.data)
  }

  async function refreshSavedJobs() {
    const result = await getSavedJobs(tokens)
    setSavedJobs(result.data)
  }

  async function refreshInterviews() {
    const result = await getCandidateInterviews(tokens)
    setInterviews(result.data)
  }

  async function submitExperience(interviewId) {
    const summary = window.prompt('Describe your interview experience:')
    if (!summary) return
    setError('')
    try {
      await submitInterviewExperience(
        interviewId,
        {
          overall_rating: 4,
          interview_difficulty: 'MEDIUM',
          experience_summary: summary,
        },
        tokens,
      )
      await refreshInterviews()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function submitRecruitmentReview(applicationId) {
    const comments = window.prompt('Share feedback about the recruitment process:')
    if (!comments) return
    setError('')
    try {
      await submitRecruitmentFeedback(
        applicationId,
        {
          overall_rating: 4,
          communication_rating: 4,
          process_clarity_rating: 4,
          timeliness_rating: 4,
          comments,
        },
        tokens,
      )
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function apply(jobId) {
    const resume = resumes.find((item) => item.is_default) || resumes[0]
    if (!resume) {
      setError('Upload a resume before applying for a job.')
      return
    }
    setError('')
    try {
      await applyForJob(jobId, resume.id, null, tokens)
      await refreshApplications()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function toggleSavedJob(jobId) {
    setError('')
    try {
      if (savedJobs.some((saved) => saved.job_id === jobId)) {
        await unsaveJob(jobId, tokens)
      } else {
        await saveJob(jobId, tokens)
      }
      await refreshSavedJobs()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function withdraw(applicationId) {
    setError('')
    try {
      await withdrawApplication(applicationId, tokens)
      await refreshApplications()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function searchForJobs(event) {
    event.preventDefault()
    setError('')
    try {
      const result = await searchJobs({
        keyword: jobKeyword,
        location: jobLocation,
      })
      setJobs(result.data)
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

      <NotificationPanel tokens={tokens} />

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

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Discover jobs</p>
            <h2>Published opportunities</h2>
          </div>
        </div>
        <form className="profile-form" onSubmit={searchForJobs}>
          <div className="field-grid">
            <label>
              Keyword
              <input
                value={jobKeyword}
                onChange={(event) => setJobKeyword(event.target.value)}
              />
            </label>
            <label>
              Location
              <input
                value={jobLocation}
                onChange={(event) => setJobLocation(event.target.value)}
              />
            </label>
          </div>
          <button className="primary-button">Search jobs</button>
        </form>
        {jobs.length === 0 ? (
          <p className="empty-state">No published jobs match your search.</p>
        ) : (
          <div className="resume-list">
            {jobs.map((job) => (
              <article className="resume-row" key={job.id}>
                <div>
                  <strong>{job.title}</strong>
                  <span>
                    {job.location || 'Location flexible'}
                    {' · '}
                    {job.employment_type.replaceAll('_', ' ').toLowerCase()}
                  </span>
                </div>
                <div className="resume-actions">
                  <button
                    type="button"
                    onClick={() => toggleSavedJob(job.id)}
                  >
                    {savedJobs.some((saved) => saved.job_id === job.id)
                      ? 'Unsave'
                      : 'Save'}
                  </button>
                  {applications.some(
                    (application) =>
                      application.job_id === job.id &&
                      application.status !== 'WITHDRAWN',
                  ) ? (
                    <button type="button" disabled>
                      Applied
                    </button>
                  ) : (
                    <button
                      type="button"
                      onClick={() => apply(job.id)}
                    >
                      Apply
                    </button>
                  )}
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Your applications</p>
            <h2>Application status</h2>
          </div>
        </div>
        {applications.length === 0 ? (
          <p className="empty-state">You have not applied for any jobs yet.</p>
        ) : (
          <div className="resume-list">
            {applications.map((application) => (
              <article className="resume-row" key={application.id}>
                <div>
                  <strong>{application.job_title}</strong>
                  <span>
                    {application.status.replaceAll('_', ' ').toLowerCase()}
                    {' · '}
                    {application.job_location || 'Location flexible'}
                  </span>
                </div>
                {application.status !== 'WITHDRAWN' &&
                  application.status !== 'HIRED' &&
                  application.status !== 'REJECTED' && (
                    <div className="resume-actions">
                      <button
                        className="danger-button"
                        type="button"
                        onClick={() => withdraw(application.id)}
                      >
                        Withdraw
                      </button>
                    </div>
                  )}
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Saved jobs</p>
            <h2>Opportunities to revisit</h2>
          </div>
        </div>
        {savedJobs.length === 0 ? (
          <p className="empty-state">You have no saved jobs.</p>
        ) : (
          <div className="resume-list">
            {savedJobs.map((saved) => (
              <article className="resume-row" key={saved.job_id}>
                <div>
                  <strong>{saved.job_title}</strong>
                  <span>
                    {saved.job_location || 'Location flexible'}
                    {' · '}
                    {saved.employment_type.replaceAll('_', ' ').toLowerCase()}
                  </span>
                </div>
                <div className="resume-actions">
                  <button
                    type="button"
                    onClick={() => toggleSavedJob(saved.job_id)}
                  >
                    Unsave
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Interviews</p>
            <h2>Scheduled and completed interviews</h2>
          </div>
        </div>
        {interviews.length === 0 ? (
          <p className="empty-state">You have no scheduled interviews.</p>
        ) : (
          <div className="resume-list">
            {interviews.map((interview) => (
              <article className="resume-row" key={interview.id}>
                <div>
                  <strong>
                    {interview.interview_round || 'Interview'} ·{' '}
                    {interview.interview_type.replaceAll('_', ' ').toLowerCase()}
                  </strong>
                  <span>
                    {new Date(interview.scheduled_at).toLocaleString()}
                    {' · '}
                    {interview.status}
                  </span>
                </div>
                {interview.status === 'COMPLETED' && (
                  <div className="resume-actions">
                    <button
                      type="button"
                      onClick={() => submitExperience(interview.id)}
                    >
                      Share experience
                    </button>
                  </div>
                )}
              </article>
            ))}
          </div>
        )}
      </section>

      {applications.length > 0 && (
        <section className="panel">
          <div className="panel-heading">
            <div>
              <p className="eyebrow">Recruitment feedback</p>
              <h2>Share your application experience</h2>
            </div>
          </div>
          <div className="resume-list">
            {applications
              .filter((application) =>
                ['REJECTED', 'HIRED', 'SHORTLISTED'].includes(application.status),
              )
              .map((application) => (
                <article className="resume-row" key={application.id}>
                  <div>
                    <strong>{application.job_title}</strong>
                    <span>{application.status}</span>
                  </div>
                  <button
                    type="button"
                    onClick={() =>
                      submitRecruitmentReview(application.id)
                    }
                  >
                    Submit feedback
                  </button>
                </article>
              ))}
          </div>
        </section>
      )}
    </main>
  )
}

function RecruiterDashboard({ tokens, onLogout }) {
  const [user, setUser] = useState(null)
  const [companies, setCompanies] = useState([])
  const [categories, setCategories] = useState([])
  const [jobs, setJobs] = useState([])
  const [jobCompanyId, setJobCompanyId] = useState('')
  const [jobCategoryId, setJobCategoryId] = useState('')
  const [jobTitle, setJobTitle] = useState('')
  const [jobDescription, setJobDescription] = useState('')
  const [jobLocation, setJobLocation] = useState('')
  const [jobEmploymentType, setJobEmploymentType] = useState('FULL_TIME')
  const [jobWorkMode, setJobWorkMode] = useState('ON_SITE')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [designation, setDesignation] = useState('')
  const [department, setDepartment] = useState('')
  const [companyName, setCompanyName] = useState('')
  const [companyWebsite, setCompanyWebsite] = useState('')
  const [interviews, setInterviews] = useState([])

  useEffect(() => {
    let active = true

    Promise.all([
      getCurrentUser(tokens),
      getRecruiterProfile(tokens),
      getRecruiterCompanies(tokens),
      getJobCategories(),
      getRecruiterJobs(tokens),
      getRecruiterInterviews(tokens),
    ])
      .then(([
        userResult,
        profileResult,
        companiesResult,
        categoriesResult,
        jobsResult,
        interviewsResult,
      ]) => {
        if (!active) return
        setUser(userResult)
        setDesignation(profileResult.data.designation || '')
        setDepartment(profileResult.data.department || '')
        setCompanies(companiesResult.data)
        setCategories(categoriesResult.data)
        setJobs(jobsResult.data)
        setInterviews(interviewsResult.data)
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

  async function saveProfile(event) {
    event.preventDefault()
    setError('')
    try {
      const result = await updateRecruiterProfile(
        {
          designation: designation || null,
          department: department || null,
        },
        tokens,
      )
      setDesignation(result.data.designation || '')
      setDepartment(result.data.department || '')
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function submitCompany(event) {
    event.preventDefault()
    setError('')
    try {
      const result = await createRecruiterCompany(
        {
          company_name: companyName,
          website: companyWebsite || null,
        },
        tokens,
      )
      setCompanies((current) => [result.data, ...current])
      setCompanyName('')
      setCompanyWebsite('')
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function submitJobCreation(event) {
    event.preventDefault()
    setError('')
    try {
      const result = await createJob(
        {
          company_id: Number(jobCompanyId),
          category_id: Number(jobCategoryId),
          title: jobTitle,
          description: jobDescription,
          location: jobLocation || null,
          employment_type: jobEmploymentType,
          work_mode: jobWorkMode,
        },
        tokens,
      )
      setJobs((current) => [result.data, ...current])
      setJobTitle('')
      setJobDescription('')
      setJobLocation('')
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function submitForApproval(jobId) {
    setError('')
    try {
      const result = await submitJob(jobId, tokens)
      setJobs((current) =>
        current.map((job) => (job.id === jobId ? result.data : job)),
      )
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function refreshInterviews() {
    const result = await getRecruiterInterviews(tokens)
    setInterviews(result.data)
  }

  async function changeInterviewStatus(interviewId, status) {
    setError('')
    try {
      await updateInterviewStatus(interviewId, status, null, tokens)
      await refreshInterviews()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  if (loading) {
    return <main className="loading-page">Loading recruiter workspace...</main>
  }

  return (
    <main className="dashboard">
      <header className="dashboard-header">
        <div>
          <p className="eyebrow">Recruiter workspace</p>
          <h1>Welcome, {user?.full_name}</h1>
          <p>{user?.email}</p>
        </div>
        <button className="secondary-button" onClick={onLogout}>
          Sign out
        </button>
      </header>

      <NotificationPanel tokens={tokens} />

      {error && <p className="form-error">{error}</p>}

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Recruiter profile</p>
            <h2>Professional details</h2>
          </div>
        </div>
        <form className="profile-form" onSubmit={saveProfile}>
          <div className="field-grid">
            <label>
              Designation
              <input
                value={designation}
                onChange={(event) => setDesignation(event.target.value)}
                maxLength="150"
              />
            </label>
            <label>
              Department
              <input
                value={department}
                onChange={(event) => setDepartment(event.target.value)}
                maxLength="150"
              />
            </label>
          </div>
          <button className="primary-button">Save profile</button>
        </form>
      </section>

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Companies</p>
            <h2>Create a company</h2>
          </div>
        </div>
        <form className="profile-form" onSubmit={submitCompany}>
          <div className="field-grid">
            <label>
              Company name
              <input
                value={companyName}
                onChange={(event) => setCompanyName(event.target.value)}
                minLength="2"
                required
              />
            </label>
            <label>
              Website
              <input
                type="url"
                value={companyWebsite}
                onChange={(event) => setCompanyWebsite(event.target.value)}
              />
            </label>
          </div>
          <button className="primary-button">Create company</button>
        </form>

        {companies.length === 0 ? (
          <p className="empty-state">Create your first company to get started.</p>
        ) : (
          <div className="resume-list">
            {companies.map((company) => (
              <article className="resume-row" key={company.id}>
                <div>
                  <strong>{company.company_name}</strong>
                  <span>
                    {company.website || 'No website'}
                    {' · '}
                    {company.verification_status}
                  </span>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Job postings</p>
            <h2>Create and submit jobs</h2>
          </div>
        </div>
        <form className="profile-form" onSubmit={submitJobCreation}>
          <div className="field-grid">
            <label>
              Company
              <select
                value={jobCompanyId}
                onChange={(event) => setJobCompanyId(event.target.value)}
                required
              >
                <option value="">Select a company</option>
                {companies.map((company) => (
                  <option value={company.id} key={company.id}>
                    {company.company_name}
                  </option>
                ))}
              </select>
            </label>
            <label>
              Category
              <select
                value={jobCategoryId}
                onChange={(event) => setJobCategoryId(event.target.value)}
                required
              >
                <option value="">Select a category</option>
                {categories.map((category) => (
                  <option value={category.id} key={category.id}>
                    {category.name}
                  </option>
                ))}
              </select>
            </label>
          </div>
          <label>
            Job title
            <input
              value={jobTitle}
              onChange={(event) => setJobTitle(event.target.value)}
              minLength="3"
              required
            />
          </label>
          <label>
            Description
            <textarea
              value={jobDescription}
              onChange={(event) => setJobDescription(event.target.value)}
              minLength="20"
              rows="5"
              required
            />
          </label>
          <div className="field-grid">
            <label>
              Location
              <input
                value={jobLocation}
                onChange={(event) => setJobLocation(event.target.value)}
              />
            </label>
            <label>
              Employment type
              <select
                value={jobEmploymentType}
                onChange={(event) => setJobEmploymentType(event.target.value)}
              >
                <option value="FULL_TIME">Full time</option>
                <option value="PART_TIME">Part time</option>
                <option value="CONTRACT">Contract</option>
                <option value="INTERNSHIP">Internship</option>
                <option value="TEMPORARY">Temporary</option>
              </select>
            </label>
            <label>
              Work mode
              <select
                value={jobWorkMode}
                onChange={(event) => setJobWorkMode(event.target.value)}
              >
                <option value="ON_SITE">On site</option>
                <option value="REMOTE">Remote</option>
                <option value="HYBRID">Hybrid</option>
              </select>
            </label>
          </div>
          <button className="primary-button">Create draft</button>
        </form>

        {jobs.length === 0 ? (
          <p className="empty-state">No job postings yet.</p>
        ) : (
          <div className="resume-list">
            {jobs.map((job) => (
              <article className="resume-row" key={job.id}>
                <div>
                  <strong>{job.title}</strong>
                  <span>
                    {job.location || 'Location flexible'} · {job.status}
                  </span>
                </div>
                {(job.status === 'DRAFT' || job.status === 'REJECTED') && (
                  <div className="resume-actions">
                    <button type="button" onClick={() => submitForApproval(job.id)}>
                      Submit for approval
                    </button>
                  </div>
                )}
              </article>
            ))}
          </div>
        )}
      </section>
      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Interview operations</p>
            <h2>Scheduled interviews</h2>
          </div>
        </div>
        {interviews.length === 0 ? (
          <p className="empty-state">No interviews scheduled yet.</p>
        ) : (
          <div className="resume-list">
            {interviews.map((interview) => (
              <article className="resume-row" key={interview.id}>
                <div>
                  <strong>Application #{interview.application_id}</strong>
                  <span>
                    {new Date(interview.scheduled_at).toLocaleString()}
                    {' · '}
                    {interview.status}
                  </span>
                </div>
                {['SCHEDULED', 'RESCHEDULED'].includes(interview.status) && (
                  <div className="resume-actions">
                    <button
                      type="button"
                      onClick={() =>
                        changeInterviewStatus(interview.id, 'COMPLETED')
                      }
                    >
                      Mark completed
                    </button>
                    <button
                      className="danger-button"
                      type="button"
                      onClick={() =>
                        changeInterviewStatus(interview.id, 'CANCELLED')
                      }
                    >
                      Cancel
                    </button>
                  </div>
                )}
              </article>
            ))}
          </div>
        )}
      </section>
    </main>
  )
}

async function fetchAdminData(tokens) {
  const [
    overviewResult,
    usersResult,
    companiesResult,
    jobsResult,
    reviewsResult,
    experiencesResult,
  ] = await Promise.all([
    getAdminOverview(tokens),
    getAdminUsers(tokens),
    getCompaniesForAdmin(tokens),
    getPendingJobs(tokens),
    getReviewsForAdmin(tokens),
    getInterviewExperiencesForAdmin(tokens),
  ])
  return {
    overview: overviewResult.data,
    users: usersResult.data,
    companies: companiesResult.data,
    jobs: jobsResult.data,
    reviews: reviewsResult.data,
    experiences: experiencesResult.data,
  }
}

function AdminDashboard({ tokens, onLogout }) {
  const [data, setData] = useState({
    overview: null,
    users: [],
    companies: [],
    jobs: [],
    reviews: [],
    experiences: [],
  })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    fetchAdminData(tokens)
      .then((result) => {
        if (active) {
          setData(result)
          setError('')
        }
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

  async function refresh() {
    try {
      const result = await fetchAdminData(tokens)
      setData(result)
      setError('')
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function changeUserStatus(user) {
    setError('')
    try {
      await setAdminUserActive(user.id, !user.is_active, tokens)
      await refresh()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function decideCompany(companyId, verificationStatus) {
    const reason =
      verificationStatus === 'REJECTED'
        ? window.prompt('Reason for rejecting this company:')
        : null
    if (verificationStatus === 'REJECTED' && !reason) return
    setError('')
    try {
      await moderateCompany(companyId, verificationStatus, reason, tokens)
      await refresh()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function decideJob(jobId, approved) {
    setError('')
    try {
      await reviewJob(jobId, approved, tokens)
      await refresh()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function decideReview(reviewId, moderationStatus) {
    const reason =
      moderationStatus === 'REJECTED'
        ? window.prompt('Reason for rejecting this review:')
        : null
    if (moderationStatus === 'REJECTED' && !reason) return
    setError('')
    try {
      await moderateReview(reviewId, moderationStatus, reason, tokens)
      await refresh()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  async function decideExperience(experienceId, moderationStatus) {
    const reason =
      moderationStatus === 'REJECTED'
        ? window.prompt('Reason for rejecting this experience:')
        : null
    if (moderationStatus === 'REJECTED' && !reason) return
    setError('')
    try {
      await moderateInterviewExperience(
        experienceId,
        moderationStatus,
        reason,
        tokens,
      )
      await refresh()
    } catch (requestError) {
      setError(requestError.message)
    }
  }

  if (loading) {
    return <main className="loading-page">Loading administrator workspace...</main>
  }

  if (!data.overview) {
    return (
      <main className="loading-page">
        <p className="form-error">{error || 'Administrator data is unavailable.'}</p>
        <button className="primary-button" onClick={onLogout}>
          Return to sign in
        </button>
      </main>
    )
  }

  const metrics = [
    ['Users', data.overview.users_total],
    ['Candidates', data.overview.candidates_total],
    ['Recruiters', data.overview.recruiters_total],
    ['Active accounts', data.overview.active_users],
    ['Pending companies', data.overview.pending_companies],
    ['Jobs awaiting approval', data.overview.pending_jobs],
    ['Applications', data.overview.applications_total],
    ['Reviews awaiting moderation', data.overview.pending_reviews],
    [
      'Interview experiences awaiting moderation',
      data.overview.pending_interview_experiences,
    ],
  ]

  return (
    <main className="dashboard">
      <header className="dashboard-header">
        <div>
          <p className="eyebrow">Administrator workspace</p>
          <h1>Platform overview</h1>
          <p>Review activity and moderate platform content.</p>
        </div>
        <button className="secondary-button" onClick={onLogout}>
          Sign out
        </button>
      </header>

      <NotificationPanel tokens={tokens} />
      {error && <p className="form-error">{error}</p>}

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Platform activity</p>
            <h2>Overview</h2>
          </div>
        </div>
        <div className="field-grid">
          {metrics.map(([label, value]) => (
            <article className="resume-row" key={label}>
              <strong>{label}</strong>
              <span>{value}</span>
            </article>
          ))}
        </div>
      </section>

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Company verification</p>
            <h2>Pending companies</h2>
          </div>
        </div>
        {data.companies.length === 0 ? (
          <p className="empty-state">No companies are waiting for review.</p>
        ) : (
          <div className="resume-list">
            {data.companies.map((company) => (
              <article className="resume-row" key={company.id}>
                <div>
                  <strong>{company.company_name}</strong>
                  <span>{company.website || company.industry || 'Company profile'}</span>
                </div>
                <div className="resume-actions">
                  <button
                    type="button"
                    onClick={() => decideCompany(company.id, 'VERIFIED')}
                  >
                    Verify
                  </button>
                  <button
                    className="danger-button"
                    type="button"
                    onClick={() => decideCompany(company.id, 'REJECTED')}
                  >
                    Reject
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Job approval</p>
            <h2>Pending job postings</h2>
          </div>
        </div>
        {data.jobs.length === 0 ? (
          <p className="empty-state">No job postings are waiting for approval.</p>
        ) : (
          <div className="resume-list">
            {data.jobs.map((job) => (
              <article className="resume-row" key={job.id}>
                <div>
                  <strong>{job.title}</strong>
                  <span>{job.location || 'Location flexible'}</span>
                </div>
                <div className="resume-actions">
                  <button type="button" onClick={() => decideJob(job.id, true)}>
                    Approve
                  </button>
                  <button
                    className="danger-button"
                    type="button"
                    onClick={() => decideJob(job.id, false)}
                  >
                    Reject
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Company reviews</p>
            <h2>Pending reviews</h2>
          </div>
        </div>
        {data.reviews.length === 0 ? (
          <p className="empty-state">No company reviews are waiting for moderation.</p>
        ) : (
          <div className="resume-list">
            {data.reviews.map((review) => (
              <article className="resume-row" key={review.id}>
                <div>
                  <strong>{review.rating}/5 rating</strong>
                  <span>{review.review || 'No written review.'}</span>
                </div>
                <div className="resume-actions">
                  <button
                    type="button"
                    onClick={() => decideReview(review.id, 'APPROVED')}
                  >
                    Approve
                  </button>
                  <button
                    className="danger-button"
                    type="button"
                    onClick={() => decideReview(review.id, 'REJECTED')}
                  >
                    Reject
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Interview experiences</p>
            <h2>Pending moderation</h2>
          </div>
        </div>
        {data.experiences.length === 0 ? (
          <p className="empty-state">
            No interview experiences are waiting for moderation.
          </p>
        ) : (
          <div className="resume-list">
            {data.experiences.map((experience) => (
              <article className="resume-row" key={experience.id}>
                <div>
                  <strong>
                    {experience.overall_rating}/5 · {experience.interview_difficulty}
                  </strong>
                  <span>{experience.experience_summary}</span>
                </div>
                <div className="resume-actions">
                  <button
                    type="button"
                    onClick={() =>
                      decideExperience(experience.id, 'APPROVED')
                    }
                  >
                    Approve
                  </button>
                  <button
                    className="danger-button"
                    type="button"
                    onClick={() =>
                      decideExperience(experience.id, 'REJECTED')
                    }
                  >
                    Reject
                  </button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <div className="panel-heading">
          <div>
            <p className="eyebrow">Account management</p>
            <h2>Platform users</h2>
          </div>
        </div>
        {data.users.length === 0 ? (
          <p className="empty-state">No accounts found.</p>
        ) : (
          <div className="resume-list">
            {data.users.map((user) => (
              <article className="resume-row" key={user.id}>
                <div>
                  <strong>{user.full_name}</strong>
                  <span>
                    {user.email} · {user.role_name}
                    {' · '}
                    {user.is_email_verified ? 'Verified' : 'Unverified'}
                  </span>
                </div>
                <button
                  className={user.is_active ? 'danger-button' : ''}
                  type="button"
                  onClick={() => changeUserStatus(user)}
                >
                  {user.is_active ? 'Deactivate' : 'Activate'}
                </button>
              </article>
            ))}
          </div>
        )}
      </section>
    </main>
  )
}

function AuthenticatedWorkspace({ tokens, onLogout }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    getCurrentUser(tokens)
      .then((result) => {
        if (active) setUser(result)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [tokens])

  if (loading) {
    return <main className="loading-page">Loading workspace...</main>
  }

  if (user?.role_name === 'RECRUITER') {
    return <RecruiterDashboard tokens={tokens} onLogout={onLogout} />
  }
  if (user?.role_name === 'ADMIN') {
    return <AdminDashboard tokens={tokens} onLogout={onLogout} />
  }
  return <CandidateDashboard tokens={tokens} onLogout={onLogout} />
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

  return <AuthenticatedWorkspace tokens={tokens} onLogout={handleLogout} />
}

export default App
