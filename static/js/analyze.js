/* analyze.js — Full analysis page interactivity */

// ── DOM refs ─────────────────────────────────────────────────────────────
const analyzeForm    = document.getElementById('analyzeForm');
const resumeInput    = document.getElementById('resumeInput');
const uploadZone     = document.getElementById('uploadZone');
const uploadPlaceholder = document.getElementById('uploadPlaceholder');
const uploadPreview  = document.getElementById('uploadPreview');
const uploadFilename = document.getElementById('uploadFilename');
const uploadFilesize = document.getElementById('uploadFilesize');
const removeFileBtn  = document.getElementById('removeFile');
const jdText         = document.getElementById('jdText');
const jdCharCount    = document.getElementById('jdCharCount');
const analyzeBtn     = document.getElementById('analyzeBtn');
const loadingOverlay = document.getElementById('loadingOverlay');
const resultsSection = document.getElementById('resultsSection');

// ── Upload Zone: Drag & Drop + Click ─────────────────────────────────────
uploadZone.addEventListener('click', (e) => {
  if (e.target !== removeFileBtn && !removeFileBtn.contains(e.target)) {
    resumeInput.click();
  }
});

uploadZone.addEventListener('dragover', (e) => {
  e.preventDefault();
  uploadZone.classList.add('drag-over');
});

uploadZone.addEventListener('dragleave', () => uploadZone.classList.remove('drag-over'));

uploadZone.addEventListener('drop', (e) => {
  e.preventDefault();
  uploadZone.classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (file) handleFileSelect(file);
});

resumeInput.addEventListener('change', () => {
  if (resumeInput.files[0]) handleFileSelect(resumeInput.files[0]);
});

function handleFileSelect(file) {
  if (!file.name.toLowerCase().endsWith('.pdf')) {
    showToast('Only PDF files are accepted.', 'danger');
    return;
  }
  if (file.size > 5 * 1024 * 1024) {
    showToast('File size must be under 5 MB.', 'danger');
    return;
  }

  // Create a new FileList-like input
  const dt = new DataTransfer();
  dt.items.add(file);
  resumeInput.files = dt.files;

  uploadFilename.textContent = file.name;
  uploadFilesize.textContent = formatBytes(file.size);
  uploadPlaceholder.classList.add('d-none');
  uploadPreview.classList.remove('d-none');
  uploadZone.classList.add('has-file');
}

removeFileBtn.addEventListener('click', (e) => {
  e.stopPropagation();
  resumeInput.value = '';
  uploadPlaceholder.classList.remove('d-none');
  uploadPreview.classList.add('d-none');
  uploadZone.classList.remove('has-file');
});

// ── JD char counter ───────────────────────────────────────────────────────
jdText.addEventListener('input', () => {
  const len = jdText.value.length;
  jdCharCount.textContent = `${len.toLocaleString()} characters`;
  jdCharCount.className = len < 100 ? 'text-danger' : len < 300 ? 'text-warning' : 'text-success';
});

// ── Form Submit → Analysis ─────────────────────────────────────────────────
analyzeForm.addEventListener('submit', async (e) => {
  e.preventDefault();

  if (!resumeInput.files[0]) {
    showToast('Please upload a PDF resume.', 'danger');
    return;
  }
  if (jdText.value.trim().length < 50) {
    showToast('Please paste a fuller job description (at least 50 characters).', 'danger');
    return;
  }

  // Show loading
  analyzeBtn.disabled = true;
  loadingOverlay.classList.remove('d-none');
  resultsSection.classList.add('d-none');
  animateLoadingSteps();

  const formData = new FormData(analyzeForm);

  try {
    const res = await fetch('/analyze', { method: 'POST', body: formData });
    const data = await res.json();

    if (!res.ok || data.error) {
      throw new Error(data.error || 'Analysis failed. Please try again.');
    }

    renderResults(data);

  } catch (err) {
    showToast(err.message, 'danger');
  } finally {
    loadingOverlay.classList.add('d-none');
    analyzeBtn.disabled = false;
    clearLoadingSteps();
  }
});

// ── Loading Step Animation ────────────────────────────────────────────────
let loadingTimer;
function animateLoadingSteps() {
  const steps = ['ls1', 'ls2', 'ls3', 'ls4'];
  const msgs = [
    'Extracting text from PDF...',
    'Detecting skills with NLP...',
    'Calculating ATS score...',
    'Building recommendations...',
  ];
  let i = 0;

  function advance() {
    if (i > 0) document.getElementById(steps[i - 1]).classList.replace('active', 'done');
    if (i < steps.length) {
      document.getElementById(steps[i]).classList.add('active');
      document.getElementById('loadingMsg').textContent = msgs[i];
      i++;
      loadingTimer = setTimeout(advance, 900);
    }
  }
  advance();
}

function clearLoadingSteps() {
  clearTimeout(loadingTimer);
  ['ls1','ls2','ls3','ls4'].forEach(id => {
    const el = document.getElementById(id);
    el.classList.remove('active', 'done');
  });
}

// ── Render Results ────────────────────────────────────────────────────────
function renderResults(data) {
  resultsSection.classList.remove('d-none');
  resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });

  // Job title
  document.getElementById('resultJobTitle').textContent =
    data.job_title !== 'Not specified' ? `For: ${data.job_title}` : '';

  // Score ring
  animateScoreRing(data.ats_score, data.score_badge);

  // Badge
  const badge = document.getElementById('scoreBadge');
  badge.textContent = getScoreLabel(data.ats_score);
  badge.className = `badge fs-6 rounded-pill px-4 py-2 bg-${data.score_badge}`;

  // Breakdown bars
  renderBreakdown(data.breakdown);

  // Skills
  document.getElementById('matchedCount').textContent = data.matched_skills.length;
  document.getElementById('missingCount').textContent = data.missing_skills.length;
  document.getElementById('allCount').textContent     = data.all_resume_skills.length;

  renderSkillCloud('matchedSkillsContainer', data.matched_skills, 'matched');
  renderSkillCloud('missingSkillsContainer', data.missing_skills, 'missing');
  renderSkillCloud('allSkillsContainer', data.all_resume_skills, 'neutral');

  // Suggestions
  const sugEl = document.getElementById('suggestionsContainer');
  sugEl.innerHTML = data.suggestions.map(s =>
    `<div class="suggestion-item">${escapeHtml(s)}</div>`
  ).join('');

  // Courses
  const crsEl = document.getElementById('coursesContainer');
  if (data.courses.length === 0) {
    crsEl.innerHTML = '<p class="text-muted">No course recommendations — your resume covers all required skills! 🎉</p>';
  } else {
    crsEl.innerHTML = data.courses.map(rec => `
      <div class="col-md-4 col-sm-6">
        <div class="course-card">
          <p class="course-skill-label">${escapeHtml(rec.skill)}</p>
          ${rec.courses.map(c => `
            <a href="${escapeHtml(c.url)}" target="_blank" rel="noopener noreferrer" class="course-link d-block mb-2">
              <i class="bi bi-play-circle me-1"></i>${escapeHtml(c.title)}
              <small class="d-block text-muted">${escapeHtml(c.platform)} · ${escapeHtml(c.level)}</small>
            </a>
          `).join('')}
        </div>
      </div>
    `).join('');
  }

  // Skill tab switching
  document.querySelectorAll('#skillTabs .nav-link').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('#skillTabs .nav-link').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const tab = btn.dataset.tab;
      ['matched', 'missing', 'all'].forEach(t => {
        document.getElementById(`${t}SkillsPane`).classList.toggle('d-none', t !== tab);
      });
    });
  });
}

function animateScoreRing(score, badge) {
  const ring = document.getElementById('scoreRingProgress');
  const text = document.getElementById('scoreText');
  const circumference = 376.99;

  // Color by score
  const color = score >= 75 ? '#22c55e' : score >= 50 ? '#f59e0b' : '#ef4444';
  ring.style.stroke = color;

  // Animate from 0
  ring.style.strokeDashoffset = circumference;
  text.textContent = '0';

  let current = 0;
  const target = Math.round(score);
  const step = target / 50;

  const timer = setInterval(() => {
    current = Math.min(current + step, target);
    text.textContent = Math.round(current);
    const offset = circumference - (current / 100) * circumference;
    ring.style.strokeDashoffset = offset;
    if (current >= target) clearInterval(timer);
  }, 20);
}

function renderBreakdown(breakdown) {
  const labels = {
    skill_match: 'Skill Match',
    text_similarity: 'Text Similarity',
    section_completeness: 'Section Completeness',
    keyword_density: 'Keyword Density',
  };
  const maxes = { skill_match: 40, text_similarity: 25, section_completeness: 20, keyword_density: 15 };

  const el = document.getElementById('breakdownItems');
  el.innerHTML = Object.entries(breakdown).map(([key, val]) => {
    const pct = Math.round((val / maxes[key]) * 100);
    return `
      <div class="breakdown-item">
        <div class="breakdown-label">
          <span>${labels[key] || key}</span>
          <span>${val}/${maxes[key]}</span>
        </div>
        <div class="breakdown-bar">
          <div class="breakdown-fill" style="width:${pct}%"></div>
        </div>
      </div>
    `;
  }).join('');
}

function renderSkillCloud(containerId, skills, type) {
  const el = document.getElementById(containerId);
  if (!skills.length) {
    el.innerHTML = `<span class="text-muted small">None detected</span>`;
    return;
  }
  el.innerHTML = skills.map(s =>
    `<span class="skill-pill ${type}">${escapeHtml(s)}</span>`
  ).join('');
}

function getScoreLabel(score) {
  if (score >= 80) return '🚀 Excellent Match';
  if (score >= 65) return '✅ Strong Match';
  if (score >= 50) return '⚡ Moderate Match';
  if (score >= 30) return '⚠️ Weak Match';
  return '❌ Poor Match';
}

// ── Reset Form ────────────────────────────────────────────────────────────
function resetForm() {
  analyzeForm.reset();
  resumeInput.value = '';
  uploadPlaceholder.classList.remove('d-none');
  uploadPreview.classList.add('d-none');
  uploadZone.classList.remove('has-file');
  jdCharCount.textContent = '0 characters';
  resultsSection.classList.add('d-none');
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ── Utilities ─────────────────────────────────────────────────────────────
function formatBytes(bytes) {
  if (bytes < 1024) return bytes + ' B';
  if (bytes < 1048576) return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / 1048576).toFixed(1) + ' MB';
}

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

function showToast(message, type = 'info') {
  const container = document.querySelector('.container.mt-3') || document.querySelector('.container');
  const alert = document.createElement('div');
  alert.className = `alert alert-${type} alert-dismissible fade show shadow-sm`;
  alert.innerHTML = `
    <i class="bi bi-exclamation-triangle me-2"></i>${escapeHtml(message)}
    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
  `;
  container.prepend(alert);
  setTimeout(() => { try { bootstrap.Alert.getOrCreateInstance(alert).close(); } catch(e){} }, 6000);
}
