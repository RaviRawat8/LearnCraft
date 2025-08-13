# LearnCraft Web Application - Personalized Quiz Recommendation System
# Author: Generated for Educational AI Project
# Date: August 2025

from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os
from recommendation_system import PersonalizedQuizRecommender
import warnings
warnings.filterwarnings('ignore')

app = Flask(__name__)
app.secret_key = 'learncraft_secret_key_2025'

# Global variables for data
students_df = None
quizzes_df = None
interactions_df = None
recommender = None

def load_data():
    """Load all CSV files and initialize recommender"""
    global students_df, quizzes_df, interactions_df, recommender

    try:
        students_df = pd.read_csv('students.csv')
        quizzes_df = pd.read_csv('quizzes.csv')
        interactions_df = pd.read_csv('interactions.csv')

        # Initialize and train recommender
        recommender = PersonalizedQuizRecommender()
        recommender.load_data('students.csv', 'quizzes.csv', 'interactions.csv')
        recommender.preprocess_data()
        recommender.train_collaborative_filter()
        recommender.train_performance_predictor()

        print("✅ Data loaded and recommender trained successfully!")
        return True
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return False

# Load data on startup
load_data()

@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Student login/identification page"""
    if request.method == 'POST':
        student_id = request.form['student_id']

        # Validate student ID
        if students_df is not None and student_id in students_df['student_id'].values:
            session['student_id'] = student_id
            session['login_time'] = datetime.now().isoformat()

            # Get student info
            student_info = students_df[students_df['student_id'] == student_id].iloc[0]
            session['student_info'] = student_info.to_dict()

            flash(f'Welcome back, {student_id}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid Student ID. Please try again.', 'error')

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    """Student dashboard with performance overview and recommendations"""
    if 'student_id' not in session:
        return redirect(url_for('login'))

    student_id = session['student_id']

    # Get student performance data
    student_interactions = interactions_df[interactions_df['student_id'] == student_id] if interactions_df is not None else pd.DataFrame()

    # Calculate performance metrics
    performance_metrics = {}
    if not student_interactions.empty:
        performance_metrics = {
            'total_quizzes': len(student_interactions),
            'average_score': round(student_interactions['score'].mean(), 1),
            'best_score': round(student_interactions['score'].max(), 1),
            'total_time_spent': round(student_interactions['time_taken_minutes'].sum(), 1),
            'average_time': round(student_interactions['time_taken_minutes'].mean(), 1),
            'completion_rate': round((student_interactions['completed'].sum() / len(student_interactions)) * 100, 1),
            'favorite_topics': student_interactions['topic'].value_counts().head(3).to_dict()
        }
    else:
        performance_metrics = {
            'total_quizzes': 0,
            'average_score': 0,
            'best_score': 0,
            'total_time_spent': 0,
            'average_time': 0,
            'completion_rate': 0,
            'favorite_topics': {}
        }

    # Get personalized recommendations
    recommendations = []
    if recommender is not None:
        try:
            recommendations = recommender.get_hybrid_recommendations(student_id, 5)
        except Exception as e:
            print(f"Error getting recommendations: {e}")
            recommendations = []

    return render_template('dashboard.html', 
                         student_id=student_id,
                         performance=performance_metrics,
                         recommendations=recommendations,
                         student_info=session.get('student_info', {}))

@app.route('/take_quiz', methods=['GET', 'POST'])
def take_quiz():
    """Quiz taking interface"""
    global interactions_df  # <-- Move this here

    if 'student_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'GET':
        # Show quiz selection form
        quiz_id = request.args.get('quiz_id', '')
        topic = request.args.get('topic', '')
        difficulty = request.args.get('difficulty', '')

        return render_template('take_quiz.html', 
                             quiz_id=quiz_id, 
                             topic=topic, 
                             difficulty=difficulty,
                             available_topics=quizzes_df['topic'].unique().tolist() if quizzes_df is not None else [],
                             available_difficulties=['beginner', 'intermediate', 'advanced'])

    elif request.method == 'POST':
        # Process quiz submission
        student_id = session['student_id']
        quiz_id = request.form['quiz_id']
        topic = request.form['topic']
        difficulty = request.form['difficulty']
        confidence = int(request.form['confidence'])

        # Simulate quiz taking (in real app, this would be actual questions)
        simulated_score = simulate_quiz_performance(student_id, topic, difficulty)
        time_taken = np.random.normal(20, 5)  # Simulated time

        # Record interaction
        new_interaction = {
            'interaction_id': f'INT_{len(interactions_df)+1:05d}',
            'student_id': student_id,
            'quiz_id': quiz_id,
            'topic': topic,
            'difficulty_level': difficulty,
            'attempt_number': 1,  # Simplified
            'score': simulated_score,
            'time_taken_minutes': round(time_taken, 1),
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'hints_used': 0,  # Simplified
            'confidence_level': confidence,
            'completed': True,
            'session_id': f'SES_{np.random.randint(10000, 99999)}'
        }

        # Add to interactions dataframe (in production, save to database)
        if interactions_df is not None:
            interactions_df = pd.concat([interactions_df, pd.DataFrame([new_interaction])], ignore_index=True)
            interactions_df.to_csv('interactions.csv', index=False)  # <-- Add this line

        # Store quiz result in session for display
        session['last_quiz_result'] = {
            'quiz_id': quiz_id,
            'topic': topic,
            'difficulty': difficulty,
            'score': simulated_score,
            'time_taken': round(time_taken, 1),
            'confidence': confidence
        }

        flash(f'Quiz completed! You scored {simulated_score:.1f}%', 'success')
        return redirect(url_for('quiz_result'))

@app.route('/quiz_result')
def quiz_result():
    """Display quiz results and recommendations"""
    if 'student_id' not in session or 'last_quiz_result' not in session:
        return redirect(url_for('dashboard'))

    result = session['last_quiz_result']
    student_id = session['student_id']

    # Get updated recommendations after quiz
    recommendations = []
    if recommender is not None:
        try:
            # Retrain with new data point (simplified)
            recommender.interactions_df = interactions_df
            recommender.preprocess_data()
            recommendations = recommender.get_hybrid_recommendations(student_id, 3)
        except Exception as e:
            print(f"Error getting updated recommendations: {e}")

    # Performance feedback based on score
    feedback = generate_feedback(result['score'], result['difficulty'])

    return render_template('quiz_result.html', 
                         result=result,
                         feedback=feedback,
                         recommendations=recommendations)

@app.route('/performance_analytics')
def performance_analytics():
    """Detailed performance analytics page"""
    if 'student_id' not in session:
        return redirect(url_for('login'))

    student_id = session['student_id']
    student_interactions = interactions_df[interactions_df['student_id'] == student_id] if interactions_df is not None else pd.DataFrame()

    analytics_data = {}
    if not student_interactions.empty:
        # Topic-wise performance
        topic_performance = student_interactions.groupby('topic').agg({
            'score': ['mean', 'count'],
            'time_taken_minutes': 'mean'
        }).round(2)

        topic_performance.columns = ['avg_score', 'attempts', 'avg_time']
        analytics_data['topic_performance'] = topic_performance.to_dict('index')

        # Difficulty progression
        difficulty_performance = student_interactions.groupby('difficulty_level')['score'].mean().round(2)
        analytics_data['difficulty_performance'] = difficulty_performance.to_dict()

        # Learning progression over time
        student_interactions_sorted = student_interactions.sort_values('timestamp')
        analytics_data['score_progression'] = student_interactions_sorted[['timestamp', 'score', 'topic']].to_dict('records')

        # Strengths and weaknesses
        best_topics = topic_performance[topic_performance['avg_score'] >= 70].index.tolist()
        weak_topics = topic_performance[topic_performance['avg_score'] < 60].index.tolist()

        analytics_data['strengths'] = best_topics[:5]
        analytics_data['weaknesses'] = weak_topics[:5]

    return render_template('analytics.html', 
                         analytics=analytics_data,
                         student_id=student_id)

@app.route('/api/recommendations/<student_id>')
def api_get_recommendations(student_id):
    """API endpoint to get recommendations"""
    if recommender is None:
        return jsonify({'error': 'Recommender not initialized'}), 500

    try:
        recommendations = recommender.get_hybrid_recommendations(student_id, 5)
        return jsonify({'recommendations': recommendations})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/quiz_info/<quiz_id>')
def api_get_quiz_info(quiz_id):
    """API endpoint to get quiz information"""
    if quizzes_df is None:
        return jsonify({'error': 'Quiz data not loaded'}), 500

    quiz_info = quizzes_df[quizzes_df['quiz_id'] == quiz_id]
    if quiz_info.empty:
        return jsonify({'error': 'Quiz not found'}), 404

    return jsonify(quiz_info.iloc[0].to_dict())

@app.route('/admin')
def admin():
    """Admin dashboard for system overview"""
    if interactions_df is None:
        return render_template('admin.html', stats={})

    # System statistics
    stats = {
        'total_students': len(students_df) if students_df is not None else 0,
        'total_quizzes': len(quizzes_df) if quizzes_df is not None else 0,
        'total_interactions': len(interactions_df),
        'average_score': round(interactions_df['score'].mean(), 2),
        'most_popular_topics': interactions_df['topic'].value_counts().head(5).to_dict(),
        'difficulty_distribution': interactions_df['difficulty_level'].value_counts().to_dict(),
        'daily_activity': interactions_df.groupby(interactions_df['timestamp'].str[:10]).size().tail(7).to_dict()
    }

    return render_template('admin.html', stats=stats)

# Save students_df to students.csv
if students_df is not None:
    students_df.to_csv('students.csv', index=False)

# Save quizzes_df to quizzes.csv
if quizzes_df is not None:
    quizzes_df.to_csv('quizzes.csv', index=False)

def simulate_quiz_performance(student_id, topic, difficulty):
    """Simulate quiz performance based on student profile"""
    if students_df is None:
        return 75.0

    student_info = students_df[students_df['student_id'] == student_id]
    if student_info.empty:
        return 75.0

    student = student_info.iloc[0]

    # Base score influenced by student skill level and quiz difficulty
    base_score = 60

    # Adjust for student skill level
    if student['initial_skill_level'] == 'advanced':
        base_score += 20
    elif student['initial_skill_level'] == 'intermediate':
        base_score += 10

    # Adjust for quiz difficulty
    if difficulty == 'beginner':
        base_score += 15
    elif difficulty == 'advanced':
        base_score -= 15

    # Add randomness and motivation factor
    final_score = base_score * student['motivation_level'] + np.random.normal(0, 10)

    return max(0, min(100, round(final_score, 1)))

def generate_feedback(score, difficulty):
    """Generate personalized feedback based on performance"""
    if score >= 90:
        return {
            'level': 'excellent',
            'message': f'Outstanding performance on {difficulty} level! You are ready for more advanced challenges.',
            'color': 'success'
        }
    elif score >= 75:
        return {
            'level': 'good',
            'message': f'Great job on this {difficulty} quiz! Keep up the consistent progress.',
            'color': 'success'
        }
    elif score >= 60:
        return {
            'level': 'satisfactory', 
            'message': f'Good effort! Consider reviewing the {difficulty} concepts for better understanding.',
            'color': 'warning'
        }
    else:
        return {
            'level': 'needs_improvement',
            'message': f'This {difficulty} topic needs more practice. Try some easier quizzes first.',
            'color': 'danger'
        }

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
