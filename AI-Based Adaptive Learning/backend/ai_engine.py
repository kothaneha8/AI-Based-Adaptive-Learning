import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.tree import DecisionTreeClassifier
from typing import List, Dict, Tuple
import json

class AdaptiveLearningEngine:
    """AI Engine for personalized learning recommendations"""
    
    def __init__(self):
        self.difficulty_model = None
        self.weak_topic_predictor = DecisionTreeClassifier(max_depth=5, random_state=42)
        
    def calculate_student_similarity(self, student_profile: Dict, all_profiles: List[Dict]) -> np.ndarray:
        """
        Collaborative Filtering: Find similar students based on skill levels and performance
        """
        if not all_profiles:
            return np.array([])
        
        # Extract skill vectors
        current_skills = self._profile_to_vector(student_profile)
        other_skills = [self._profile_to_vector(p) for p in all_profiles]
        
        # Calculate cosine similarity
        similarities = cosine_similarity([current_skills], other_skills)[0]
        return similarities
    
    def _profile_to_vector(self, profile: Dict) -> np.ndarray:
        """Convert student profile to numerical vector"""
        skill_levels = profile.get('skill_levels', {})
        
        # Common topics
        topics = ['math', 'science', 'english', 'history', 'programming', 
                 'physics', 'chemistry', 'biology', 'literature', 'geography']
        
        vector = [skill_levels.get(topic, 0.5) for topic in topics]
        return np.array(vector)
    
    def recommend_content_collaborative(self, student_id: int, student_profile: Dict, 
                                       all_students: List[Dict], 
                                       quiz_attempts: List[Dict],
                                       all_content: List[Dict]) -> List[Tuple[int, float]]:
        """
        Recommend content based on what similar students liked
        Returns: List of (content_id, score) tuples
        """
        # Find similar students
        other_profiles = [s for s in all_students if s.get('id') != student_id]
        similarities = self.calculate_student_similarity(student_profile, other_profiles)
        
        if len(similarities) == 0:
            return self._recommend_by_difficulty(student_profile, all_content)
        
        # Get top 5 similar students
        top_indices = np.argsort(similarities)[-5:][::-1]
        similar_student_ids = [other_profiles[i]['id'] for i in top_indices]
        
        # Find content they performed well on
        content_scores = {}
        for attempt in quiz_attempts:
            if attempt['student_id'] in similar_student_ids and attempt['score'] > 0.7:
                content_id = attempt['content_id']
                content_scores[content_id] = content_scores.get(content_id, 0) + attempt['score']
        
        # Sort by score
        recommendations = sorted(content_scores.items(), key=lambda x: x[1], reverse=True)
        return recommendations[:10]
    
    def _recommend_by_difficulty(self, student_profile: Dict, all_content: List[Dict]) -> List[Tuple[int, float]]:
        """Fallback: Recommend based on difficulty matching"""
        avg_skill = np.mean(list(student_profile.get('skill_levels', {'default': 0.5}).values()))
        
        recommendations = []
        for content in all_content:
            difficulty = content.get('difficulty_level', 0.5)
            # Match difficulty to student level (prefer slightly challenging)
            score = 1.0 - abs(difficulty - (avg_skill + 0.1))
            recommendations.append((content['id'], score))
        
        return sorted(recommendations, key=lambda x: x[1], reverse=True)[:10]
    
    def adjust_difficulty(self, student_performance: List[float], current_difficulty: float) -> float:
        """
        Reinforcement Learning: Adjust difficulty based on recent performance
        """
        if not student_performance:
            return current_difficulty
        
        recent_performance = student_performance[-5:]  # Last 5 attempts
        avg_score = np.mean(recent_performance)
        
        # Adaptive adjustment
        if avg_score > 0.8:
            # Student doing well, increase difficulty
            new_difficulty = min(1.0, current_difficulty + 0.1)
        elif avg_score < 0.5:
            # Student struggling, decrease difficulty
            new_difficulty = max(0.1, current_difficulty - 0.15)
        else:
            # Keep similar difficulty
            new_difficulty = current_difficulty
        
        return round(new_difficulty, 2)
    
    def predict_weak_topics(self, student_profile: Dict, quiz_history: List[Dict]) -> List[str]:
        """
        Use ML to predict which topics student might struggle with
        """
        if len(quiz_history) < 3:
            # Not enough data, return topics with low skill levels
            skill_levels = student_profile.get('skill_levels', {})
            weak_topics = [topic for topic, level in skill_levels.items() if level < 0.6]
            return weak_topics
        
        # Analyze performance patterns
        topic_performance = {}
        for attempt in quiz_history:
            topic = attempt.get('topic', 'unknown')
            score = attempt.get('score', 0.5)
            
            if topic not in topic_performance:
                topic_performance[topic] = []
            topic_performance[topic].append(score)
        
        # Identify weak topics (avg score < 0.6)
        weak_topics = []
        for topic, scores in topic_performance.items():
            avg_score = np.mean(scores)
            if avg_score < 0.6:
                weak_topics.append(topic)
        
        return weak_topics
    
    def generate_learning_path(self, student_profile: Dict, available_content: List[Dict],
                               weak_topics: List[str]) -> List[int]:
        """
        Generate personalized learning path
        Priority: 1) Weak topics, 2) Prerequisites, 3) Interests, 4) Difficulty match
        """
        skill_levels = student_profile.get('skill_levels', {})
        interests = student_profile.get('interests', [])
        
        scored_content = []
        
        for content in available_content:
            score = 0.0
            topic = content.get('topic', '')
            difficulty = content.get('difficulty_level', 0.5)
            
            # Priority 1: Weak topics (highest weight)
            if topic in weak_topics:
                score += 10.0
            
            # Priority 2: Match to student's current skill level
            student_skill = skill_levels.get(topic, 0.5)
            difficulty_match = 1.0 - abs(difficulty - (student_skill + 0.1))
            score += difficulty_match * 5.0
            
            # Priority 3: Student interests
            if topic in interests:
                score += 3.0
            
            # Priority 4: Prefer easier content for weak topics
            if topic in weak_topics and difficulty < 0.6:
                score += 2.0
            
            scored_content.append((content['id'], score))
        
        # Sort by score and return content IDs
        scored_content.sort(key=lambda x: x[1], reverse=True)
        learning_path = [content_id for content_id, _ in scored_content]
        
        return learning_path
    
    def update_student_skills(self, student_profile: Dict, quiz_attempt: Dict) -> Dict:
        """
        Update student skill levels based on quiz performance
        """
        topic = quiz_attempt.get('topic', '')
        score = quiz_attempt.get('score', 0.0)
        
        skill_levels = student_profile.get('skill_levels', {})
        current_skill = skill_levels.get(topic, 0.5)
        
        # Weighted update: 70% current skill + 30% new performance
        new_skill = (current_skill * 0.7) + (score * 0.3)
        skill_levels[topic] = round(new_skill, 2)
        
        student_profile['skill_levels'] = skill_levels
        
        # Update performance history
        performance_history = student_profile.get('performance_history', [])
        performance_history.append({
            'topic': topic,
            'score': score,
            'timestamp': quiz_attempt.get('attempted_at', '')
        })
        student_profile['performance_history'] = performance_history[-20:]  # Keep last 20
        
        return student_profile
    
    def suggest_remedial_content(self, weak_topics: List[str], 
                                 all_content: List[Dict]) -> List[Dict]:
        """
        Suggest easier content for topics student is struggling with
        """
        remedial_content = []
        
        for content in all_content:
            topic = content.get('topic', '')
            difficulty = content.get('difficulty_level', 0.5)
            
            # Find easier content (difficulty < 0.5) for weak topics
            if topic in weak_topics and difficulty < 0.5:
                remedial_content.append(content)
        
        return remedial_content[:5]  # Top 5 remedial items


# Singleton instance
ai_engine = AdaptiveLearningEngine()
