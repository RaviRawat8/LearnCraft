
# Personalized Quiz Recommendation System
# Based on LearnCraft Educational Platform
# Author: [Your Name]
# Date: August 2025

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.neighbors import NearestNeighbors
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

class PersonalizedQuizRecommender:
    """
    Personalized Quiz Recommendation System using Hybrid Approach:
    1. Collaborative Filtering (User-based and Item-based)
    2. Content-based Filtering
    3. Knowledge Tracing Components
    4. Rule-based Logic
    """

    def __init__(self):
        self.students_df = None
        self.quizzes_df = None
        self.interactions_df = None
        self.user_item_matrix = None
        self.knn_model = None
        self.scaler = StandardScaler()
        self.performance_model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.topic_difficulty_map = {}

    def load_data(self, students_file, quizzes_file, interactions_file):
        """Load datasets from CSV files"""
        print("🔄 Loading datasets...")
        self.students_df = pd.read_csv(students_file)
        self.quizzes_df = pd.read_csv(quizzes_file)
        self.interactions_df = pd.read_csv(interactions_file)
        print(f"✅ Loaded {len(self.students_df)} students, {len(self.quizzes_df)} quizzes, {len(self.interactions_df)} interactions")

    def preprocess_data(self):
        """Preprocess data for recommendation algorithms"""
        print("🔄 Preprocessing data...")

        # Create user-item interaction matrix
        self.user_item_matrix = self.interactions_df.pivot_table(
            index='student_id', 
            columns='quiz_id', 
            values='score', 
            fill_value=0
        )

        # Create topic difficulty mapping
        self.topic_difficulty_map = self.quizzes_df.groupby('topic')['difficulty_level'].apply(list).to_dict()

        # Calculate student performance profiles
        student_profiles = self.interactions_df.groupby('student_id').agg({
            'score': ['mean', 'std', 'count'],
            'time_taken_minutes': 'mean',
            'hints_used': 'mean',
            'confidence_level': 'mean'
        }).round(2)

        student_profiles.columns = ['avg_score', 'score_std', 'num_attempts', 'avg_time', 'avg_hints', 'avg_confidence']
        self.student_profiles = student_profiles.fillna(0)

        # Calculate quiz difficulty scores
        quiz_profiles = self.interactions_df.groupby('quiz_id').agg({
            'score': 'mean',
            'time_taken_minutes': 'mean',
            'hints_used': 'mean'
        }).round(2)

        quiz_profiles.columns = ['avg_score', 'avg_time', 'avg_hints']
        self.quiz_profiles = quiz_profiles.fillna(0)

        print("✅ Data preprocessing completed")

    def train_collaborative_filter(self):
        """Train collaborative filtering model using KNN"""
        print("🔄 Training collaborative filtering model...")

        # Normalize the user-item matrix
        matrix_normalized = self.user_item_matrix.values
        matrix_normalized = np.nan_to_num(matrix_normalized)

        # Train KNN model for user-based collaborative filtering
        self.knn_model = NearestNeighbors(n_neighbors=10, metric='cosine', algorithm='brute')
        self.knn_model.fit(matrix_normalized)

        print("✅ Collaborative filtering model trained")

    def train_performance_predictor(self):
        """Train model to predict student performance on quizzes"""
        print("🔄 Training performance prediction model...")

        # Prepare features for performance prediction
        feature_data = []
        labels = []

        for _, interaction in self.interactions_df.iterrows():
            student_id = interaction['student_id']
            quiz_id = interaction['quiz_id']

            # Get student features
            student_data = self.students_df[self.students_df['student_id'] == student_id].iloc[0]
            quiz_data = self.quizzes_df[self.quizzes_df['quiz_id'] == quiz_id].iloc[0]

            # Create feature vector
            features = [
                1 if student_data['learning_style'] == 'visual' else 0,
                1 if student_data['learning_style'] == 'auditory' else 0,
                1 if student_data['learning_style'] == 'kinesthetic' else 0,
                1 if student_data['initial_skill_level'] == 'beginner' else 0,
                1 if student_data['initial_skill_level'] == 'intermediate' else 0,
                1 if student_data['initial_skill_level'] == 'advanced' else 0,
                1 if quiz_data['difficulty_level'] == 'beginner' else 0,
                1 if quiz_data['difficulty_level'] == 'intermediate' else 0,
                1 if quiz_data['difficulty_level'] == 'advanced' else 0,
                quiz_data['estimated_time'],
                quiz_data['num_questions'],
                student_data['motivation_level']
            ]

            feature_data.append(features)
            labels.append(1 if interaction['score'] >= 70 else 0)  # Success threshold

        # Train the model
        X_train, X_test, y_train, y_test = train_test_split(feature_data, labels, test_size=0.2, random_state=42)

        self.performance_model.fit(X_train, y_train)

        # Evaluate model
        y_pred = self.performance_model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(y_test, y_pred, average='weighted')

        print(f"✅ Performance model trained - Accuracy: {accuracy:.3f}, Precision: {precision:.3f}, Recall: {recall:.3f}")
        return accuracy, precision, recall, f1

    def get_collaborative_recommendations(self, student_id, n_recommendations=5):
        """Get recommendations using collaborative filtering"""
        if student_id not in self.user_item_matrix.index:
            return []

        # Find similar users
        user_index = self.user_item_matrix.index.get_loc(student_id)
        user_vector = self.user_item_matrix.iloc[user_index:user_index+1].values

        distances, indices = self.knn_model.kneighbors(user_vector, n_neighbors=6)
        similar_users = [self.user_item_matrix.index[i] for i in indices.flatten()[1:]]

        # Get quizzes taken by similar users but not by target user
        user_quizzes = set(self.user_item_matrix.columns[self.user_item_matrix.loc[student_id] > 0])
        recommendations = []

        for similar_user in similar_users:
            similar_user_quizzes = set(self.user_item_matrix.columns[self.user_item_matrix.loc[similar_user] > 0])
            new_quizzes = similar_user_quizzes - user_quizzes

            for quiz in new_quizzes:
                if quiz not in [rec['quiz_id'] for rec in recommendations]:
                    score = self.user_item_matrix.loc[similar_user, quiz]
                    recommendations.append({
                        'quiz_id': quiz,
                        'predicted_score': score,
                        'reason': 'Similar students performed well'
                    })

        return sorted(recommendations, key=lambda x: x['predicted_score'], reverse=True)[:n_recommendations]

    def get_content_based_recommendations(self, student_id, n_recommendations=5):
        """Get recommendations using content-based filtering"""
        student_data = self.students_df[self.students_df['student_id'] == student_id]
        if student_data.empty:
            return []

        student = student_data.iloc[0]
        student_interactions = self.interactions_df[self.interactions_df['student_id'] == student_id]

        # Find topics where student performed well
        topic_performance = student_interactions.groupby('topic')['score'].mean()
        good_topics = topic_performance[topic_performance >= 70].index.tolist()

        recommendations = []

        # Recommend similar topics or next difficulty level
        for topic in good_topics:
            available_quizzes = self.quizzes_df[
                (self.quizzes_df['topic'] == topic) & 
                (~self.quizzes_df['quiz_id'].isin(student_interactions['quiz_id']))
            ]

            for _, quiz in available_quizzes.iterrows():
                recommendations.append({
                    'quiz_id': quiz['quiz_id'],
                    'topic': quiz['topic'],
                    'difficulty': quiz['difficulty_level'],
                    'reason': f'Good performance in {topic}'
                })

        return recommendations[:n_recommendations]

    def get_rule_based_recommendations(self, student_id, n_recommendations=5):
        """Get recommendations using rule-based logic"""
        student_interactions = self.interactions_df[self.interactions_df['student_id'] == student_id]

        if student_interactions.empty:
            # New student - recommend beginner quizzes
            beginner_quizzes = self.quizzes_df[self.quizzes_df['difficulty_level'] == 'beginner'].sample(n_recommendations)
            return [{'quiz_id': quiz_id, 'reason': 'Beginner recommendation'} for quiz_id in beginner_quizzes['quiz_id']]

        recommendations = []

        # Analyze recent performance
        recent_performance = student_interactions.tail(5)['score'].mean()

        if recent_performance >= 80:
            # Student doing well - suggest harder content
            recommended_difficulty = 'advanced'
            reason = 'Ready for advanced challenges'
        elif recent_performance >= 60:
            # Average performance - maintain current level
            recommended_difficulty = 'intermediate'
            reason = 'Consistent intermediate progress'
        else:
            # Struggling - suggest easier content
            recommended_difficulty = 'beginner'
            reason = 'Building foundational skills'

        # Find untaken quizzes at recommended difficulty
        taken_quizzes = set(student_interactions['quiz_id'])
        available_quizzes = self.quizzes_df[
            (self.quizzes_df['difficulty_level'] == recommended_difficulty) & 
            (~self.quizzes_df['quiz_id'].isin(taken_quizzes))
        ]

        for _, quiz in available_quizzes.head(n_recommendations).iterrows():
            recommendations.append({
                'quiz_id': quiz['quiz_id'],
                'topic': quiz['topic'],
                'difficulty': quiz['difficulty_level'],
                'reason': reason
            })

        return recommendations

    def get_hybrid_recommendations(self, student_id, n_recommendations=10):
        """Combine all recommendation approaches"""
        print(f"🎯 Generating recommendations for student {student_id}")

        # Get recommendations from each approach
        collaborative_recs = self.get_collaborative_recommendations(student_id, 4)
        content_recs = self.get_content_based_recommendations(student_id, 3)
        rule_recs = self.get_rule_based_recommendations(student_id, 3)

        # Combine and rank recommendations
        all_recommendations = []

        # Add collaborative filtering recommendations (weight: 0.4)
        for rec in collaborative_recs:
            rec['method'] = 'collaborative'
            rec['weight'] = 0.4
            all_recommendations.append(rec)

        # Add content-based recommendations (weight: 0.3)
        for rec in content_recs:
            rec['method'] = 'content_based'
            rec['weight'] = 0.3
            all_recommendations.append(rec)

        # Add rule-based recommendations (weight: 0.3)
        for rec in rule_recs:
            rec['method'] = 'rule_based'
            rec['weight'] = 0.3
            all_recommendations.append(rec)

        # Remove duplicates and rank
        seen_quizzes = set()
        final_recommendations = []

        for rec in all_recommendations:
            if rec['quiz_id'] not in seen_quizzes:
                # Add quiz metadata
                quiz_info = self.quizzes_df[self.quizzes_df['quiz_id'] == rec['quiz_id']].iloc[0]
                rec.update({
                    'topic': quiz_info['topic'],
                    'difficulty': quiz_info['difficulty_level'],
                    'estimated_time': quiz_info['estimated_time']
                })

                final_recommendations.append(rec)
                seen_quizzes.add(rec['quiz_id'])

                if len(final_recommendations) >= n_recommendations:
                    break

        return final_recommendations

    def evaluate_recommendations(self, test_interactions=None, n_recommendations=5):
        """Evaluate recommendation system performance"""
        print("🔄 Evaluating recommendation system...")

        if test_interactions is None:
            # Use recent interactions as test set
            test_interactions = self.interactions_df.sample(200, random_state=42)

        metrics = {
            'precision_at_k': [],
            'recall_at_k': [],
            'hit_rate': 0
        }

        total_users = 0

        for student_id in test_interactions['student_id'].unique()[:50]:  # Sample for speed
            # Get actual quizzes taken by student
            actual_quizzes = set(test_interactions[test_interactions['student_id'] == student_id]['quiz_id'])

            # Get recommendations
            recommendations = self.get_hybrid_recommendations(student_id, n_recommendations)
            recommended_quizzes = set([rec['quiz_id'] for rec in recommendations])

            # Calculate metrics
            if recommended_quizzes:
                intersection = actual_quizzes.intersection(recommended_quizzes)
                precision = len(intersection) / len(recommended_quizzes) if recommended_quizzes else 0
                recall = len(intersection) / len(actual_quizzes) if actual_quizzes else 0
                hit = 1 if intersection else 0

                metrics['precision_at_k'].append(precision)
                metrics['recall_at_k'].append(recall)
                metrics['hit_rate'] += hit

            total_users += 1

        # Calculate final metrics
        final_metrics = {
            'precision_at_k': np.mean(metrics['precision_at_k']) if metrics['precision_at_k'] else 0,
            'recall_at_k': np.mean(metrics['recall_at_k']) if metrics['recall_at_k'] else 0,
            'hit_rate': metrics['hit_rate'] / total_users if total_users > 0 else 0
        }

        print(f"✅ Evaluation completed:")
        print(f"   Precision@{n_recommendations}: {final_metrics['precision_at_k']:.3f}")
        print(f"   Recall@{n_recommendations}: {final_metrics['recall_at_k']:.3f}")
        print(f"   Hit Rate: {final_metrics['hit_rate']:.3f}")

        return final_metrics

    def visualize_system_performance(self):
        """Create visualizations of system performance"""
        print("🔄 Creating performance visualizations...")

        fig, axes = plt.subplots(2, 2, figsize=(15, 12))

        # 1. Student Performance Distribution
        axes[0,0].hist(self.interactions_df['score'], bins=30, alpha=0.7, color='skyblue')
        axes[0,0].set_title('Distribution of Quiz Scores')
        axes[0,0].set_xlabel('Score')
        axes[0,0].set_ylabel('Frequency')

        # 2. Topic Performance Heatmap
        topic_difficulty_scores = self.interactions_df.pivot_table(
            index='topic', columns='difficulty_level', values='score', aggfunc='mean'
        )
        sns.heatmap(topic_difficulty_scores, annot=True, cmap='YlOrRd', ax=axes[0,1])
        axes[0,1].set_title('Average Scores by Topic and Difficulty')

        # 3. Student Learning Progress
        sample_students = self.interactions_df['student_id'].unique()[:5]
        for student in sample_students:
            student_data = self.interactions_df[self.interactions_df['student_id'] == student].sort_values('timestamp')
            student_data['attempt_num'] = range(len(student_data))
            axes[1,0].plot(student_data['attempt_num'], student_data['score'], marker='o', alpha=0.7)

        axes[1,0].set_title('Learning Progress for Sample Students')
        axes[1,0].set_xlabel('Attempt Number')
        axes[1,0].set_ylabel('Score')

        # 4. Difficulty Level Distribution
        difficulty_counts = self.interactions_df['difficulty_level'].value_counts()
        axes[1,1].pie(difficulty_counts.values, labels=difficulty_counts.index, autopct='%1.1f%%')
        axes[1,1].set_title('Distribution of Quiz Difficulties')

        plt.tight_layout()
        plt.savefig('system_performance_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()

        print("✅ Performance visualizations saved as 'system_performance_analysis.png'")

def main():
    """Main function to run the recommendation system"""
    print("🚀 Personalized Quiz Recommendation System")
    print("=" * 50)

    # Initialize system
    recommender = PersonalizedQuizRecommender()

    # Load and preprocess data
    recommender.load_data('students.csv', 'quizzes.csv', 'interactions.csv')
    recommender.preprocess_data()

    # Train models
    recommender.train_collaborative_filter()
    accuracy, precision, recall, f1 = recommender.train_performance_predictor()

    # Test recommendations for sample students
    sample_students = ['STU_0001', 'STU_0010', 'STU_0025']

    for student_id in sample_students:
        print(f"\n🎯 Recommendations for {student_id}:")
        recommendations = recommender.get_hybrid_recommendations(student_id, 5)

        for i, rec in enumerate(recommendations, 1):
            print(f"   {i}. {rec['topic']} ({rec['difficulty']}) - {rec['reason']}")

    # Evaluate system
    metrics = recommender.evaluate_recommendations()

    # Create visualizations
    recommender.visualize_system_performance()

    print("\n✅ Recommendation system evaluation completed!")
    return recommender, metrics

if __name__ == "__main__":
    recommender, metrics = main()
