// LearnCraft Web Application JavaScript

document.addEventListener('DOMContentLoaded', function() {
    console.log('LearnCraft initialized');

    // Initialize all interactive components
    initializeTooltips();
    initializeProgressBars();
    initializeTimers();
    initializeRecommendations();

    // Add smooth scrolling
    addSmoothScrolling();
});

// Initialize Bootstrap tooltips
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Animate progress bars
function initializeProgressBars() {
    const progressBars = document.querySelectorAll('.progress-bar');
    progressBars.forEach(bar => {
        const width = bar.style.width;
        bar.style.width = '0%';
        setTimeout(() => {
            bar.style.transition = 'width 1s ease-in-out';
            bar.style.width = width;
        }, 100);
    });
}

// Initialize quiz timers
function initializeTimers() {
    const timerElement = document.getElementById('quiz-timer');
    if (timerElement) {
        startQuizTimer(parseInt(timerElement.dataset.duration) || 1800); // 30 min default
    }
}

// Quiz timer functionality
function startQuizTimer(duration) {
    const timerDisplay = document.getElementById('timer');
    if (!timerDisplay) return;

    let timeLeft = duration;

    const timer = setInterval(() => {
        const minutes = Math.floor(timeLeft / 60);
        const seconds = timeLeft % 60;

        timerDisplay.textContent = 
            `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;

        // Change color when time is running out
        if (timeLeft <= 60) {
            timerDisplay.className = 'timer-display text-danger';
        } else if (timeLeft <= 300) {
            timerDisplay.className = 'timer-display text-warning';
        }

        if (timeLeft <= 0) {
            clearInterval(timer);
            handleTimeUp();
        }

        timeLeft--;
    }, 1000);
}

// Handle quiz time up
function handleTimeUp() {
    alert('Time is up! The quiz will be submitted automatically.');
    const form = document.querySelector('form');
    if (form) {
        form.submit();
    }
}

// Initialize recommendation interactions
function initializeRecommendations() {
    const recommendationCards = document.querySelectorAll('.recommendation-card');
    recommendationCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.classList.add('shadow-lg');
        });

        card.addEventListener('mouseleave', function() {
            this.classList.remove('shadow-lg');
        });
    });
}

// Add smooth scrolling to anchor links
function addSmoothScrolling() {
    const anchors = document.querySelectorAll('a[href^="#"]');
    anchors.forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });
}

// Quiz form validation
function validateQuizForm() {
    const topic = document.getElementById('topic').value;
    const difficulty = document.getElementById('difficulty').value;
    const confidence = document.getElementById('confidence').value;

    if (!topic || !difficulty || !confidence) {
        alert('Please fill in all required fields before starting the quiz.');
        return false;
    }

    return true;
}

// Real-time quiz info updates
function updateQuizInfo(topic, difficulty) {
    const quizInfo = document.getElementById('quiz-info');
    if (!quizInfo || !topic || !difficulty) return;

    // Simulated quiz information
    const estimatedTimes = {
        'beginner': 15,
        'intermediate': 25,
        'advanced': 35
    };

    const numQuestions = {
        'beginner': 3,
        'intermediate': 5,
        'advanced': 7
    };

    const skillTags = {
        'photosynthesis': ['biology', 'plants', 'energy'],
        'gravity': ['physics', 'forces', 'motion'],
        'democracy': ['civics', 'government', 'society'],
        'fractions': ['mathematics', 'numbers', 'division'],
        'algebra': ['mathematics', 'equations', 'variables']
    };

    const tags = skillTags[topic] || ['critical thinking', 'analysis'];

    quizInfo.innerHTML = `
        <div class="row">
            <div class="col-md-3">
                <strong>Topic:</strong> ${topic.charAt(0).toUpperCase() + topic.slice(1)}
            </div>
            <div class="col-md-3">
                <strong>Questions:</strong> ~${numQuestions[difficulty] || 5}
            </div>
            <div class="col-md-3">
                <strong>Est. Time:</strong> ${estimatedTimes[difficulty] || 25} min
            </div>
            <div class="col-md-3">
                <strong>Skills:</strong> ${tags.slice(0, 2).join(', ')}
            </div>
        </div>
    `;
}

// Performance metrics animations
function animateMetrics() {
    const metrics = document.querySelectorAll('.result-metric h2');
    metrics.forEach((metric, index) => {
        setTimeout(() => {
            metric.classList.add('fade-in-up');
        }, index * 200);
    });
}

// Load recommendations dynamically
function loadRecommendations(studentId) {
    const recommendationsContainer = document.getElementById('recommendations-container');
    if (!recommendationsContainer) return;

    // Show loading spinner
    recommendationsContainer.innerHTML = '<div class="text-center"><div class="loading-spinner"></div> Loading recommendations...</div>';

    // Simulate API call
    fetch(`/api/recommendations/${studentId}`)
        .then(response => response.json())
        .then(data => {
            displayRecommendations(data.recommendations);
        })
        .catch(error => {
            console.error('Error loading recommendations:', error);
            recommendationsContainer.innerHTML = '<div class="alert alert-warning">Unable to load recommendations. Please try again.</div>';
        });
}

// Display recommendations
function displayRecommendations(recommendations) {
    const container = document.getElementById('recommendations-container');
    if (!container || !recommendations.length) return;

    const html = recommendations.map(rec => `
        <div class="list-group-item d-flex justify-content-between align-items-center recommendation-card">
            <div>
                <h6 class="mb-1">${rec.topic} 
                    <span class="badge bg-${getDifficultyColor(rec.difficulty)}">
                        ${rec.difficulty}
                    </span>
                </h6>
                <p class="mb-1 text-muted">${rec.reason}</p>
                <small class="text-muted">
                    <i class="fas fa-clock"></i> ~${Math.round(rec.estimated_time)} minutes
                </small>
            </div>
            <a href="/take_quiz?quiz_id=${rec.quiz_id}&topic=${rec.topic}&difficulty=${rec.difficulty}" 
               class="btn btn-outline-primary btn-sm">
                <i class="fas fa-play"></i> Start Quiz
            </a>
        </div>
    `).join('');

    container.innerHTML = html;
    initializeRecommendations(); // Re-initialize interactions
}

// Get badge color for difficulty
function getDifficultyColor(difficulty) {
    const colors = {
        'beginner': 'success',
        'intermediate': 'warning',
        'advanced': 'danger'
    };
    return colors[difficulty] || 'secondary';
}

// Confidence slider interactivity
document.addEventListener('input', function(e) {
    if (e.target.id === 'confidence-slider') {
        const value = e.target.value;
        const display = document.getElementById('confidence-value');
        if (display) {
            display.textContent = value + '%';
        }
    }
});

// Auto-save form data
function saveFormData() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        const inputs = form.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('change', function() {
                localStorage.setItem(`form_${this.name}`, this.value);
            });

            // Restore saved data
            const savedValue = localStorage.getItem(`form_${input.name}`);
            if (savedValue && input.value === '') {
                input.value = savedValue;
            }
        });
    });
}

// Initialize form auto-save
saveFormData();

// Performance feedback visual effects
function showPerformanceFeedback(score) {
    const feedbackElement = document.querySelector('.alert');
    if (!feedbackElement) return;

    // Add appropriate animation based on score
    if (score >= 90) {
        feedbackElement.classList.add('pulse');
    } else if (score >= 75) {
        feedbackElement.classList.add('fade-in-up');
    }

    // Confetti effect for excellent performance
    if (score >= 95) {
        showConfetti();
    }
}

// Simple confetti effect
function showConfetti() {
    // Simple implementation - in production, use a library like canvas-confetti
    const confetti = document.createElement('div');
    confetti.innerHTML = '🎉';
    confetti.style.position = 'fixed';
    confetti.style.top = '50%';
    confetti.style.left = '50%';
    confetti.style.fontSize = '3rem';
    confetti.style.zIndex = '9999';
    confetti.style.animation = 'bounce 2s ease-out';

    document.body.appendChild(confetti);

    setTimeout(() => {
        document.body.removeChild(confetti);
    }, 2000);
}

// Error handling for API calls
function handleApiError(error) {
    console.error('API Error:', error);

    // Show user-friendly error message
    const errorAlert = document.createElement('div');
    errorAlert.className = 'alert alert-danger alert-dismissible fade show';
    errorAlert.innerHTML = `
        <strong>Error:</strong> Something went wrong. Please try again.
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(errorAlert, container.firstChild);
    }
}

// Export functions for global use
window.LearnCraft = {
    updateQuizInfo,
    loadRecommendations,
    validateQuizForm,
    showPerformanceFeedback,
    handleApiError
};