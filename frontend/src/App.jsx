import { useState, useEffect } from 'react';

const API =
  import.meta.env.VITE_API_BASE_URL ||
  'http://localhost:8080/api';

const emptyForm = {
  name: '',
  email: '',
  skills: '',
  experience: 'Fresher'
};

// Turn the AI analysis into the editable review shape
function createReview(data) {
  return {
    name: data.name || '',
    email: data.email === 'Not specified' ? '' : data.email || '',
    experience_years:
      data.experience_years === 'Not specified'
        ? ''
        : String(data.experience_years ?? ''),
    summary: data.summary || '',
    skills: Array.isArray(data.skills)
      ? data.skills.join(', ')
      : typeof data.skills === 'string'
        ? data.skills
        : '',

    education: Array.isArray(data.education)
      ? data.education.map(item =>
          typeof item === 'string'
            ? { degree: item, institution: '', cgpa: '' }
            : {
                degree: item?.degree || '',
                institution: item?.institution || '',
                cgpa: item?.cgpa || ''
              }
        )
      : [],

    projects: Array.isArray(data.projects)
      ? data.projects.map(item =>
          typeof item === 'string'
            ? { name: item, description: '' }
            : {
                name: item?.name || '',
                description: item?.description || ''
              }
        )
      : [],

    work_experience: Array.isArray(data.work_experience)
      ? data.work_experience.map(item =>
          typeof item === 'string'
            ? { company: '', position: item, duration: '' }
            : {
                company: item?.company || '',
                position: item?.position || '',
                duration: item?.duration || ''
              }
        )
      : []
  };
}

export default function App() {

  // Candidate Matching
  const [jobs, setJobs] = useState([]);
  const [selectedJobId, setSelectedJobId] = useState('');
  const [matchingResults, setMatchingResults] = useState([]);
  const [matchingLoading, setMatchingLoading] = useState(false);
  const [matchingError, setMatchingError] = useState('');

  // Job Management
  const [jobForm, setJobForm] = useState({
    title: '',
    description: '',
    requiredSkills: '',
    requiredExperience: '0',
    location: ''
  });

  const [jobSaving, setJobSaving] = useState(false);
  const [jobMessage, setJobMessage] = useState('');
  const [jobError, setJobError] = useState('');

  // AI Assistant
  const [question, setQuestion] = useState(
    'What skills are important for a Python AI Engineer?'
  );
  const [answer, setAnswer] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Candidate Management
  const [candidates, setCandidates] = useState([]);
  const [candidateLoading, setCandidateLoading] = useState(false);
  const [candidateError, setCandidateError] = useState('');
  const [message, setMessage] = useState('');
  const [form, setForm] = useState(emptyForm);

  // Resume Upload
  const [resumeFile, setResumeFile] = useState(null);
  const [resumeLoading, setResumeLoading] = useState(false);
  const [resumeError, setResumeError] = useState('');
  const [resumeResult, setResumeResult] = useState(null);

  // AI Analysis
  const [analysisLoading, setAnalysisLoading] = useState(false);
  const [analysisError, setAnalysisError] = useState('');

  // Editable Recruiter Review
  const [review, setReview] = useState(null);
  const [savingReview, setSavingReview] = useState(false);

  // Update review fields
  function updateReview(field, value) {
    setReview(previous => ({
      ...previous,
      [field]: value
    }));
  }

  // Update review list items
  function updateReviewList(section, index, field, value) {
    setReview(previous => ({
      ...previous,
      [section]: previous[section].map((item, i) =>
        i === index
          ? { ...item, [field]: value }
          : item
      )
    }));
  }

  // Add review item
  function addReviewItem(section, newItem) {
    setReview(previous => ({
      ...previous,
      [section]: [...previous[section], newItem]
    }));
  }

  // Remove review item
  function removeReviewItem(section, index) {
    setReview(previous => ({
      ...previous,
      [section]: previous[section].filter(
        (_, i) => i !== index
      )
    }));
  }

  // AI Assistant
  async function ask() {
    setLoading(true);
    setError('');
    setAnswer('');

    try {
      const res = await fetch(`${API}/ai/ask`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ question })
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || 'Request failed');
      }

      setAnswer(data.answer || 'No response returned.');

    } catch (e) {
      setError(e.message);

    } finally {
      setLoading(false);
    }
  }

  // Fetch available jobs
  async function fetchJobs() {
    try {
      const response = await fetch(`${API}/jobs`);

      if (!response.ok) {
        throw new Error('Failed to load jobs');
      }

      const data = await response.json();
      setJobs(data);

    } catch (e) {
      setMatchingError(e.message);
    }
  }

  // Fetch matching candidates
  async function fetchMatchingCandidates(jobId) {
    if (!jobId) return;

    setMatchingLoading(true);
    setMatchingError('');
    setMatchingResults([]);

    try {
      const response = await fetch(
        `${API}/matching/${jobId}`
      );

      if (!response.ok) {
        throw new Error(
          'Failed to fetch matching candidates'
        );
      }

      const data = await response.json();

      setMatchingResults(
        Array.isArray(data) ? data : data.value || []
      );

    } catch (e) {
      setMatchingError(e.message);

    } finally {
      setMatchingLoading(false);
    }
  }

  // Load jobs when the component opens
  useEffect(() => {
    fetchJobs();
  }, []);

  // Keep your existing createJob, uploadResume,
  // analyzeResume, saveReviewedCandidate and other
  // functions below this point.


  // Create a new job
  async function createJob(event) {
    event.preventDefault();

    setJobSaving(true);
    setJobError('');
    setJobMessage('');

    const requiredSkills = jobForm.requiredSkills
      .split(',')
      .map(skill => skill.trim())
      .filter(Boolean);

    if (requiredSkills.length === 0) {
      setJobError('Please enter at least one required skill.');
      setJobSaving(false);
      return;
    }

    try {
      const response = await fetch(`${API}/jobs`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          title: jobForm.title.trim(),
          description: jobForm.description.trim(),
          requiredSkills,
          requiredExperience: jobForm.requiredExperience,
          location: jobForm.location.trim()
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Failed to create job.');
      }

      setJobMessage('Job created successfully!');

      setJobForm({
        title: '',
        description: '',
        requiredSkills: '',
        requiredExperience: '0',
        location: ''
      });

      await fetchJobs();

      if (data.id) {
        setSelectedJobId(data.id);
        await fetchMatchingCandidates(data.id);
      }

    } catch (error) {
      setJobError(error.message);

    } finally {
      setJobSaving(false);
    }
  }


  // Keep your existing functions below this point.


  // Load Candidates
  async function loadCandidates() {
    setCandidateLoading(true);
    setCandidateError('');

    try {
      const res = await fetch(`${API}/candidates`);

      if (!res.ok) {
        throw new Error('Could not fetch candidates');
      }

      const data = await res.json();
      setCandidates(data);
    } catch (e) {
      setCandidateError(e.message);
    } finally {
      setCandidateLoading(false);
    }
  }

  useEffect(() => {
    loadCandidates();
  }, []);

  // Register Candidate
  async function addCandidate(e) {
    e.preventDefault();
    setMessage('');
    setCandidateError('');

    try {
      const res = await fetch(`${API}/candidates`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form)
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || 'Could not add candidate');
      }

      setMessage('Candidate registered successfully!');
      setForm(emptyForm);
      await loadCandidates();
    } catch (e) {
      setCandidateError(e.message);
    }
  }

  // Save recruiter-reviewed AI candidate
  async function saveReviewedCandidate() {
    if (!review) return;

    if (!review.name.trim() || !review.email.trim()) {
      setAnalysisError('Candidate name and email are required.');
      return;
    }

    setSavingReview(true);
    setAnalysisError('');
    setMessage('');

    try {
      const candidateData = {
        name: review.name.trim(),
        email: review.email.trim(),
        skills: review.skills.trim(),
        experience: review.experience_years.trim() || 'Not specified',
        summary: review.summary.trim(),
        education: review.education,
        projects: review.projects,
        workExperience: review.work_experience
      };

      const res = await fetch(`${API}/candidates`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(candidateData)
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || 'Could not save candidate');
      }

      setMessage('Reviewed candidate saved successfully!');
      await loadCandidates();
    } catch (e) {
      setAnalysisError(e.message);
    } finally {
      setSavingReview(false);
    }
  }

  // Delete Candidate
  async function deleteCandidate(id) {
    if (!window.confirm('Are you sure you want to delete this candidate?')) {
      return;
    }

    try {
      const res = await fetch(`${API}/candidates/${id}`, {
        method: 'DELETE'
      });

      if (!res.ok) {
        throw new Error('Could not delete candidate');
      }

      setMessage('Candidate deleted successfully!');
      await loadCandidates();
    } catch (e) {
      setCandidateError(e.message);
    }
  }

  // Upload Resume
  async function uploadResume(e) {
    e.preventDefault();

    if (!resumeFile) {
      setResumeError('Please select a PDF resume.');
      return;
    }

    setResumeLoading(true);
    setResumeError('');
    setResumeResult(null);
    setReview(null);
    setAnalysisError('');

    const formData = new FormData();
    formData.append('file', resumeFile);

    try {
      const res = await fetch(`${API}/resumes/upload`, {
        method: 'POST',
        body: formData
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || 'Resume upload failed');
      }

      setResumeResult(data);
    } catch (e) {
      setResumeError(e.message);
    } finally {
      setResumeLoading(false);
    }
  }

  // Analyze Resume with Local AI
  async function analyzeResume() {
    if (!resumeResult?.extracted_text) return;

    setAnalysisLoading(true);
    setAnalysisError('');
    setReview(null);

    try {
      const res = await fetch(`${API}/resumes/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          resume_text: resumeResult.extracted_text
        })
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || 'AI analysis failed');
      }

      if (!data.analysis) {
        throw new Error('AI did not return candidate analysis.');
      }

      setReview(createReview(data.analysis));
    } catch (e) {
      setAnalysisError(e.message);
    } finally {
      setAnalysisLoading(false);
    }
  }

  // UI
  return (
    <main className="shell">
      <header>
        <div className="mark">AH</div>
        <div>
          <p className="eyebrow">LOCAL AI RECRUITMENT WORKSPACE</p>
          <h1>AzureHire AI</h1>
        </div>
      </header>

      <section className="hero">
        <span className="pill">AI Recruitment Platform</span>
        <h2>Recruitment intelligence, built step by step.</h2>
        <p>
          Manage candidates, analyze resumes and interact with your
          locally running AI assistant.
        </p>
      </section>

      {/* AI Assistant */}
      <section className="panel">
        <h2>AI Assistant</h2>

        <label htmlFor="question">Ask the AI assistant</label>
        <textarea
          id="question"
          value={question}
          onChange={e => setQuestion(e.target.value)}
          rows="4"
        />

        <button onClick={ask} disabled={loading || !question.trim()}>
          {loading ? 'Thinking...' : 'Ask AzureHire AI'}
        </button>

        {error && <p className="error">{error}</p>}

        {answer && (
          <div className="answer">
            <h3>AI Response</h3>
            <p>{answer}</p>
          </div>
        )}
      </section>

      
      {/* Job Management */}
      <section className="panel">
        <h2>Job Management</h2>

        <p>
          Create job descriptions and define the skills and
          experience required to find suitable candidates.
        </p>

        <form onSubmit={createJob}>

          <label htmlFor="job-title">Job Title</label>
          <input
            id="job-title"
            type="text"
            value={jobForm.title}
            onChange={e =>
              setJobForm({
                ...jobForm,
                title: e.target.value
              })
            }
            placeholder="e.g. Python AI Engineer"
            required
          />

          <label htmlFor="job-description">Job Description</label>
          <textarea
            id="job-description"
            rows="4"
            value={jobForm.description}
            onChange={e =>
              setJobForm({
                ...jobForm,
                description: e.target.value
              })
            }
            placeholder="Describe the role and responsibilities..."
          />

          <label htmlFor="job-skills">
            Required Skills
          </label>
          <input
            id="job-skills"
            type="text"
            value={jobForm.requiredSkills}
            onChange={e =>
              setJobForm({
                ...jobForm,
                requiredSkills: e.target.value
              })
            }
            placeholder="Python, Machine Learning, Flask, MongoDB"
            required
          />

          <label htmlFor="job-experience">
            Required Experience (Years)
          </label>
          <input
            id="job-experience"
            type="text"
            value={jobForm.requiredExperience}
            onChange={e =>
              setJobForm({
                ...jobForm,
                requiredExperience: e.target.value
              })
            }
            placeholder="e.g. 0-2 years"
          />

          <label htmlFor="job-location">Location</label>
          <input
            id="job-location"
            type="text"
            value={jobForm.location}
            onChange={e =>
              setJobForm({
                ...jobForm,
                location: e.target.value
              })
            }
            placeholder="e.g. Chennai"
          />

          <button
            type="submit"
            disabled={jobSaving || !jobForm.title.trim()}
          >
            {jobSaving ? 'Creating Job...' : 'Create Job'}
          </button>
        </form>

        {jobError && (
          <p className="error">{jobError}</p>
        )}

        {jobMessage && (
          <p className="success">{jobMessage}</p>
        )}
      </section>

      {/* Candidate Matching Dashboard */}
      <section className="panel">
        <h2>Candidate Matching</h2>
        <p>
          Find and rank candidates based on job requirements,
          skills and experience.
        </p>

        <label htmlFor="job-select">Select Job</label>

        <select
          id="job-select"
          value={selectedJobId}
          onChange={e => {
            const jobId = e.target.value;
            setSelectedJobId(jobId);
            setMatchingResults([]);
            setMatchingError('');

            if (jobId) {
              fetchMatchingCandidates(jobId);
            }
          }}
        >
          <option value="">-- Select a Job --</option>

          {jobs.map(job => (
            <option key={job.id} value={job.id}>
              {job.title}
            </option>
          ))}
        </select>

        <button
          type="button"
          onClick={fetchJobs}
        >
          Refresh Jobs
        </button>

        {matchingError && (
          <p className="error">{matchingError}</p>
        )}

        {matchingLoading && (
          <p>Finding matching candidates...</p>
        )}

        {!matchingLoading && matchingResults.length > 0 && (
          <div className="answer">
            <h3>Ranked Candidates</h3>

            {matchingResults.map((candidate, index) => (
              <div key={candidate.candidateId} className="answer">
                <h4>
                  #{index + 1} {candidate.candidateName}
                </h4>

                <p>{candidate.email}</p>

                <h3>{candidate.matchScore}% Match</h3>

                <p>
                  <strong>Skill Score:</strong>{' '}
                  {candidate.skillScore}%
                </p>

                <p>
                  <strong>Experience Score:</strong>{' '}
                  {candidate.experienceScore}%
                </p>

                <p>
                  <strong>Experience:</strong>{' '}
                  {candidate.experience} years
                </p>

                <p>
                  <strong>Matched Skills:</strong>{' '}
                  {candidate.matchedSkills.join(', ') || 'None'}
                </p>

                <p>
                  <strong>Missing Skills:</strong>{' '}
                  {candidate.missingSkills.join(', ') || 'None'}
                </p>
              </div>
            ))}
          </div>
        )}

        {!matchingLoading &&
          selectedJobId &&
          matchingResults.length === 0 &&
          !matchingError && (
            <p>No matching candidates found.</p>
          )}
      </section>


      {/* Resume Screening */}
      <section className="panel">
        <h2>Resume Screening</h2>
        <p>Upload a candidate's PDF resume and analyze it using local AI.</p>

        <form onSubmit={uploadResume}>
          <label htmlFor="resume">Select Resume (PDF)</label>
          <input
            id="resume"
            type="file"
            accept=".pdf,application/pdf"
            onChange={e => {
              setResumeFile(e.target.files[0] || null);
              setResumeError('');
              setResumeResult(null);
              setReview(null);
              setAnalysisError('');
            }}
          />

          <button type="submit" disabled={resumeLoading || !resumeFile}>
            {resumeLoading
              ? 'Processing Resume...'
              : 'Upload & Extract Resume'}
          </button>
        </form>

        {resumeError && <p className="error">{resumeError}</p>}

        {/* Extracted Resume */}
        {resumeResult && (
          <div className="answer">
            <h3>Resume Processed Successfully</h3>
            <p>
              <strong>Filename:</strong> {resumeResult.filename}
            </p>
            <p>
              <strong>Pages:</strong> {resumeResult.pages}
            </p>

            <label>Extracted Resume Text</label>
            <textarea
              value={resumeResult.extracted_text}
              readOnly
              rows="12"
            />
          </div>
        )}

        {/* AI Analysis Button */}
        {resumeResult && (
          <button
            type="button"
            onClick={analyzeResume}
            disabled={analysisLoading}
          >
            {analysisLoading
              ? 'Analyzing with AI...'
              : 'Analyze Resume with AI'}
          </button>
        )}

        {analysisError && <p className="error">{analysisError}</p>}

        {/* Editable Recruiter Review */}
        {review && (
          <div className="answer">
            <h3>AI Candidate Analysis</h3>
            <p>
              Review and correct the information extracted by AI
              before saving the candidate.
            </p>

            <label htmlFor="review-name">Candidate Name</label>
            <input
              id="review-name"
              value={review.name}
              onChange={e => updateReview('name', e.target.value)}
            />

            <label htmlFor="review-email">Email Address</label>
            <input
              id="review-email"
              type="email"
              value={review.email}
              onChange={e => updateReview('email', e.target.value)}
            />

            <label htmlFor="review-experience">Experience (Years)</label>
            <input
              id="review-experience"
              value={review.experience_years}
              onChange={e =>
                updateReview('experience_years', e.target.value)
              }
              placeholder="e.g. 0, 1, 2"
            />

            <label htmlFor="review-skills">Technical Skills</label>
            <textarea
              id="review-skills"
              rows="4"
              value={review.skills}
              onChange={e => updateReview('skills', e.target.value)}
              placeholder="Python, Java, Machine Learning"
            />

            <label htmlFor="review-summary">Professional Summary</label>
            <textarea
              id="review-summary"
              rows="5"
              value={review.summary}
              onChange={e => updateReview('summary', e.target.value)}
            />

            {/* Education */}
            <h4>Education</h4>
            <p>Edit the extracted education details below.</p>

            {review.education.map((item, index) => (
              <div key={index} className="answer">
                <label>Degree</label>
                <input
                  value={item.degree}
                  onChange={e =>
                    updateReviewList('education', index, 'degree', e.target.value)
                  }
                  placeholder="B.Tech AIML"
                />

                <label>Institution</label>
                <input
                  value={item.institution}
                  onChange={e =>
                    updateReviewList('education', index, 'institution', e.target.value)
                  }
                  placeholder="Institution name"
                />

                <label>CGPA</label>
                <input
                  value={item.cgpa}
                  onChange={e =>
                    updateReviewList('education', index, 'cgpa', e.target.value)
                  }
                  placeholder="8.89"
                />

                <button
                  type="button"
                  onClick={() => removeReviewItem('education', index)}
                >
                  Remove Education
                </button>
              </div>
            ))}

            <button
              type="button"
              onClick={() =>
                addReviewItem('education', {
                  degree: '',
                  institution: '',
                  cgpa: ''
                })
              }
            >
              + Add Education
            </button>

            {/* Projects */}
            <h4>Projects</h4>
            <p>Edit the extracted project details below.</p>

            {review.projects.map((item, index) => (
              <div key={index} className="answer">
                <label>Project Name</label>
                <input
                  value={item.name}
                  onChange={e =>
                    updateReviewList('projects', index, 'name', e.target.value)
                  }
                  placeholder="Project name"
                />

                <label>Description</label>
                <textarea
                  rows="3"
                  value={item.description}
                  onChange={e =>
                    updateReviewList('projects', index, 'description', e.target.value)
                  }
                  placeholder="Project description"
                />

                <button
                  type="button"
                  onClick={() => removeReviewItem('projects', index)}
                >
                  Remove Project
                </button>
              </div>
            ))}

            <button
              type="button"
              onClick={() =>
                addReviewItem('projects', { name: '', description: '' })
              }
            >
              + Add Project
            </button>

            {/* Work Experience */}
            <h4>Work Experience</h4>
            <p>Edit the extracted work experience details below.</p>

            {review.work_experience.map((item, index) => (
              <div key={index} className="answer">
                <label>Company</label>
                <input
                  value={item.company}
                  onChange={e =>
                    updateReviewList('work_experience', index, 'company', e.target.value)
                  }
                  placeholder="Company name"
                />

                <label>Position</label>
                <input
                  value={item.position}
                  onChange={e =>
                    updateReviewList('work_experience', index, 'position', e.target.value)
                  }
                  placeholder="Job title"
                />

                <label>Duration</label>
                <input
                  value={item.duration}
                  onChange={e =>
                    updateReviewList('work_experience', index, 'duration', e.target.value)
                  }
                  placeholder="3 months"
                />

                <button
                  type="button"
                  onClick={() => removeReviewItem('work_experience', index)}
                >
                  Remove Experience
                </button>
              </div>
            ))}

            <button
              type="button"
              onClick={() =>
                addReviewItem('work_experience', {
                  company: '',
                  position: '',
                  duration: ''
                })
              }
            >
              + Add Work Experience
            </button>

            {/* Approval */}
            <p className="muted">
              Please verify all AI-extracted information before approval.
            </p>

            <button
              type="button"
              onClick={saveReviewedCandidate}
              disabled={savingReview}
            >
              {savingReview ? 'Saving...' : 'Approve & Save Candidate'}
            </button>

            {message && <p className="success">{message}</p>}
          </div>
        )}
      </section>

      {/* Candidate Management */}
      <section className="panel candidate-panel">
        <h2>Candidate Management</h2>
        <p>Register and manage candidate information.</p>

        <form onSubmit={addCandidate}>
          <label>Candidate Name</label>
          <input
            type="text"
            value={form.name}
            onChange={e => setForm({ ...form, name: e.target.value })}
            placeholder="Enter candidate name"
            required
          />

          <label>Email Address</label>
          <input
            type="email"
            value={form.email}
            onChange={e => setForm({ ...form, email: e.target.value })}
            placeholder="Enter email address"
            required
          />

          <label>Skills</label>
          <input
            type="text"
            value={form.skills}
            onChange={e => setForm({ ...form, skills: e.target.value })}
            placeholder="Python, Java, Machine Learning"
          />

          <label>Experience</label>
          <input
            type="text"
            value={form.experience}
            onChange={e => setForm({ ...form, experience: e.target.value })}
            placeholder="Fresher or 2 years"
          />

          <button type="submit">Register Candidate</button>
        </form>

        {message && <p className="success">{message}</p>}
        {candidateError && <p className="error">{candidateError}</p>}

        <div className="candidate-heading">
          <h3>Registered Candidates ({candidates.length})</h3>
          <button onClick={loadCandidates} disabled={candidateLoading}>
            {candidateLoading ? 'Loading...' : 'Refresh'}
          </button>
        </div>

        {candidates.length === 0 && !candidateLoading && (
          <p>No candidates registered yet.</p>
        )}

        {candidates.map(candidate => (
          <div className="candidate-card" key={candidate.id}>
            <div>
              <h3>{candidate.name}</h3>
              <p>{candidate.email}</p>
              <p>
                <strong>Skills:</strong>{' '}
                {candidate.skills || 'Not provided'}
              </p>
              <p>
                <strong>Experience:</strong>{' '}
                {candidate.experience || 'Not provided'}
              </p>
            </div>

            <button
              className="delete-button"
              onClick={() => deleteCandidate(candidate.id)}
            >
              Delete
            </button>
          </div>
        ))}
      </section>

      <footer>
        React · Spring Boot · MongoDB · Python · Flask · Ollama
      </footer>
    </main>
  );
}
