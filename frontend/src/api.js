const API_URL =
  import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

const TOKEN_KEY = 'jobconnect-auth'
const refreshesInProgress = new Map()

export function getStoredTokens() {
  try {
    return JSON.parse(localStorage.getItem(TOKEN_KEY)) || null
  } catch {
    return null
  }
}

export function saveTokens(tokens) {
  localStorage.setItem(TOKEN_KEY, JSON.stringify(tokens))
}

export function clearTokens() {
  localStorage.removeItem(TOKEN_KEY)
}

async function parseResponse(response) {
  const contentType = response.headers.get('content-type') || ''

  if (contentType.includes('application/json')) {
    return response.json()
  }

  return response.text()
}

async function refreshTokens(tokens) {
  const response = await fetch(`${API_URL}/auth/refresh`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: tokens.refresh_token }),
  })

  if (!response.ok) {
    clearTokens()
    throw new Error('Your session has expired. Please sign in again.')
  }

  const data = await response.json()
  const refreshed = {
    access_token: data.access_token,
    refresh_token: data.refresh_token,
  }
  saveTokens(refreshed)
  return refreshed
}

function getRefreshedTokens(tokens) {
  const storedTokens = getStoredTokens()
  if (
    storedTokens?.refresh_token &&
    storedTokens.refresh_token !== tokens.refresh_token
  ) {
    return Promise.resolve(storedTokens)
  }

  const refreshToken = tokens.refresh_token
  let refreshPromise = refreshesInProgress.get(refreshToken)
  if (!refreshPromise) {
    refreshPromise = refreshTokens(tokens).finally(() => {
      refreshesInProgress.delete(refreshToken)
    })
    refreshesInProgress.set(refreshToken, refreshPromise)
  }

  return refreshPromise
}

export async function apiRequest(
  path,
  { method = 'GET', body, formData, responseType = 'json' } = {},
  tokens = getStoredTokens(),
) {
  const headers = {}
  let requestBody

  if (formData) {
    requestBody = formData
  } else if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    requestBody = JSON.stringify(body)
  }

  if (tokens?.access_token) {
    headers.Authorization = `Bearer ${tokens.access_token}`
  }

  let response = await fetch(`${API_URL}${path}`, {
    method,
    headers,
    body: requestBody,
  })

  if (
    response.status === 401 &&
    tokens?.refresh_token &&
    path !== '/auth/refresh'
  ) {
    const refreshed = await getRefreshedTokens(tokens)
    return apiRequest(
      path,
      { method, body, formData, responseType },
      refreshed,
    )
  }

  if (!response.ok) {
    const error = await parseResponse(response)
    const message =
      error?.error?.message || error?.message || 'Request failed.'
    throw new Error(message)
  }

  if (responseType === 'blob') {
    return response.blob()
  }

  return parseResponse(response)
}

export function loginCandidate(email, password) {
  return apiRequest('/auth/login', {
    method: 'POST',
    body: { email, password },
  })
}

export function registerCandidate(full_name, email, password, role = 'CANDIDATE') {
  return apiRequest('/auth/register', {
    method: 'POST',
    body: {
      full_name,
      email,
      password,
      role,
    },
  })
}

export function getCurrentUser(tokens) {
  return apiRequest('/auth/me', {}, tokens)
}

export function getCandidateProfile(tokens) {
  return apiRequest('/candidates/me/profile', {}, tokens)
}

export function updateCandidateProfile(profile, tokens) {
  return apiRequest(
    '/candidates/me/profile',
    { method: 'PUT', body: profile },
    tokens,
  )
}

export function getCandidateResumes(tokens) {
  return apiRequest('/candidates/me/resumes', {}, tokens)
}

export function uploadCandidateResume(file, tokens) {
  const formData = new FormData()
  formData.append('file', file)
  return apiRequest(
    '/candidates/me/resumes',
    { method: 'POST', formData },
    tokens,
  )
}

export function setDefaultResume(resumeId, tokens) {
  return apiRequest(
    `/candidates/me/resumes/${resumeId}/default`,
    { method: 'PATCH' },
    tokens,
  )
}

export function deleteResume(resumeId, tokens) {
  return apiRequest(
    `/candidates/me/resumes/${resumeId}`,
    { method: 'DELETE' },
    tokens,
  )
}

export function downloadResume(resumeId, tokens) {
  return apiRequest(
    `/candidates/me/resumes/${resumeId}/download`,
    { responseType: 'blob' },
    tokens,
  )
}

export function getRecruiterProfile(tokens) {
  return apiRequest('/companies/me/profile', {}, tokens)
}

export function updateRecruiterProfile(profile, tokens) {
  return apiRequest(
    '/companies/me/profile',
    { method: 'PUT', body: profile },
    tokens,
  )
}

export function getRecruiterCompanies(tokens) {
  return apiRequest('/companies', {}, tokens)
}

export function createRecruiterCompany(company, tokens) {
  return apiRequest(
    '/companies',
    { method: 'POST', body: company },
    tokens,
  )
}

export function updateRecruiterCompany(companyId, company, tokens) {
  return apiRequest(
    `/companies/${companyId}`,
    { method: 'PUT', body: company },
    tokens,
  )
}

export function getCompanyMembers(companyId, tokens) {
  return apiRequest(`/companies/${companyId}/members`, {}, tokens)
}

export function addCompanyMember(companyId, recruiterProfileId, companyRole, tokens) {
  return apiRequest(
    `/companies/${companyId}/members`,
    {
      method: 'POST',
      body: {
        recruiter_profile_id: recruiterProfileId,
        company_role: companyRole,
      },
    },
    tokens,
  )
}

export function removeCompanyMember(companyId, memberId, tokens) {
  return apiRequest(
    `/companies/${companyId}/members/${memberId}`,
    { method: 'DELETE' },
    tokens,
  )
}

export function getJobCategories() {
  return apiRequest('/jobs/categories')
}

export function getSkills() {
  return apiRequest('/jobs/skills')
}

export function getRecruiterJobs(tokens) {
  return apiRequest('/jobs/recruiter/me', {}, tokens)
}

export function createJob(job, tokens) {
  return apiRequest('/jobs', { method: 'POST', body: job }, tokens)
}

export function updateJob(jobId, job, tokens) {
  return apiRequest(`/jobs/${jobId}`, { method: 'PUT', body: job }, tokens)
}

export function submitJob(jobId, tokens) {
  return apiRequest(`/jobs/${jobId}/submit`, { method: 'POST' }, tokens)
}

export function closeJob(jobId, tokens) {
  return apiRequest(`/jobs/${jobId}/close`, { method: 'POST' }, tokens)
}

export function searchJobs(filters = {}) {
  const query = new URLSearchParams()
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== '' && value !== null && value !== undefined) {
      query.set(key, value)
    }
  })
  const suffix = query.toString() ? `?${query.toString()}` : ''
  return apiRequest(`/jobs${suffix}`)
}

export function getPublishedJob(jobId) {
  return apiRequest(`/jobs/${jobId}`)
}

export function applyForJob(jobId, resumeId, coverLetter, tokens) {
  return apiRequest(
    '/applications',
    {
      method: 'POST',
      body: {
        job_id: jobId,
        resume_id: resumeId,
        cover_letter: coverLetter || null,
      },
    },
    tokens,
  )
}

export function getMyApplications(tokens) {
  return apiRequest('/applications/me', {}, tokens)
}

export function withdrawApplication(applicationId, tokens) {
  return apiRequest(
    `/applications/me/${applicationId}/withdraw`,
    { method: 'POST' },
    tokens,
  )
}

export function getSavedJobs(tokens) {
  return apiRequest('/saved-jobs', {}, tokens)
}

export function saveJob(jobId, tokens) {
  return apiRequest(`/saved-jobs/${jobId}`, { method: 'POST' }, tokens)
}

export function unsaveJob(jobId, tokens) {
  return apiRequest(`/saved-jobs/${jobId}`, { method: 'DELETE' }, tokens)
}

export function getCandidateInterviews(tokens) {
  return apiRequest('/interviews/candidate/me', {}, tokens)
}

export function submitInterviewExperience(interviewId, experience, tokens) {
  return apiRequest(
    `/interviews/${interviewId}/experience`,
    { method: 'POST', body: experience },
    tokens,
  )
}

export function submitRecruitmentFeedback(applicationId, feedback, tokens) {
  return apiRequest(
    `/interviews/applications/${applicationId}/feedback`,
    { method: 'POST', body: feedback },
    tokens,
  )
}

export function getRecruiterInterviews(tokens) {
  return apiRequest('/interviews/recruiter/me', {}, tokens)
}

export function updateInterviewStatus(interviewId, status, feedback, tokens) {
  return apiRequest(
    `/interviews/${interviewId}/status`,
    { method: 'PATCH', body: { status, feedback: feedback || null } },
    tokens,
  )
}

export function scheduleInterview(applicationId, interview, tokens) {
  return apiRequest(
    `/interviews/applications/${applicationId}`,
    { method: 'POST', body: interview },
    tokens,
  )
}

export function getMyNotifications(tokens) {
  return apiRequest('/notifications/me', {}, tokens)
}

export function getUnreadNotificationCount(tokens) {
  return apiRequest('/notifications/me/unread-count', {}, tokens)
}

export function markNotificationRead(notificationId, tokens) {
  return apiRequest(
    `/notifications/me/${notificationId}/read`,
    { method: 'PATCH' },
    tokens,
  )
}

export function markAllNotificationsRead(tokens) {
  return apiRequest('/notifications/me/read-all', { method: 'POST' }, tokens)
}

export function getAdminOverview(tokens) {
  return apiRequest('/admin/overview', {}, tokens)
}

export function getAdminUsers(tokens) {
  return apiRequest('/admin/users?limit=100', {}, tokens)
}

export function setAdminUserActive(userId, isActive, tokens) {
  return apiRequest(
    `/admin/users/${userId}/status`,
    { method: 'PATCH', body: { is_active: isActive } },
    tokens,
  )
}

export function getCompaniesForAdmin(tokens) {
  return apiRequest('/admin/companies', {}, tokens)
}

export function moderateCompany(companyId, verificationStatus, reason, tokens) {
  return apiRequest(
    `/admin/companies/${companyId}/verification`,
    {
      method: 'PATCH',
      body: { verification_status: verificationStatus, reason: reason || null },
    },
    tokens,
  )
}

export function getPendingJobs(tokens) {
  return apiRequest('/jobs/admin/pending', {}, tokens)
}

export function reviewJob(jobId, approved, tokens) {
  return apiRequest(
    `/jobs/${jobId}/review`,
    { method: 'POST', body: { approved } },
    tokens,
  )
}

export function getReviewsForAdmin(tokens) {
  return apiRequest('/admin/reviews', {}, tokens)
}

export function moderateReview(reviewId, moderationStatus, reason, tokens) {
  return apiRequest(
    `/admin/reviews/${reviewId}/moderation`,
    {
      method: 'PATCH',
      body: { moderation_status: moderationStatus, reason: reason || null },
    },
    tokens,
  )
}

export function getInterviewExperiencesForAdmin(tokens) {
  return apiRequest('/admin/interview-experiences', {}, tokens)
}

export function moderateInterviewExperience(
  experienceId,
  moderationStatus,
  reason,
  tokens,
) {
  return apiRequest(
    `/admin/interview-experiences/${experienceId}/moderation`,
    {
      method: 'PATCH',
      body: { moderation_status: moderationStatus, reason: reason || null },
    },
    tokens,
  )
}
