from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    role = Column(String, default="student")  # student, teacher, admin
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student_profile = relationship("StudentProfile", back_populates="user", uselist=False)
    quiz_attempts = relationship("QuizAttempt", back_populates="student")


class StudentProfile(Base):
    __tablename__ = "student_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    learning_style = Column(String)  # visual, auditory, kinesthetic
    skill_levels = Column(JSON)  # {"math": 0.7, "science": 0.5}
    interests = Column(JSON)  # ["mathematics", "physics"]
    prior_knowledge = Column(JSON)  # {"algebra": "beginner", "calculus": "none"}
    performance_history = Column(JSON, default=list)  # Historical performance data
    
    user = relationship("User", back_populates="student_profile")


class Content(Base):
    __tablename__ = "contents"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text)
    content_type = Column(String)  # lesson, video, quiz
    topic = Column(String, index=True)
    difficulty_level = Column(Float)  # 0.0 to 1.0 (easy to hard)
    content_url = Column(String, nullable=True)
    content_data = Column(JSON, nullable=True)  # For quizzes, exercises
    prerequisites = Column(JSON)  # ["topic1", "topic2"]
    created_at = Column(DateTime, default=datetime.utcnow)
    tags = Column(JSON)  # ["beginner", "advanced"]
    
    # Relationships
    quiz_attempts = relationship("QuizAttempt", back_populates="content")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    content_id = Column(Integer, ForeignKey("contents.id"))
    score = Column(Float)  # 0.0 to 1.0
    time_taken = Column(Integer)  # in seconds
    answers = Column(JSON)  # Student's answers
    attempted_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    student = relationship("User", back_populates="quiz_attempts")
    content = relationship("Content", back_populates="quiz_attempts")


class LearningPath(Base):
    __tablename__ = "learning_paths"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    content_sequence = Column(JSON)  # [content_id1, content_id2, ...]
    current_position = Column(Integer, default=0)
    generated_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)


class Recommendation(Base):
    __tablename__ = "recommendations"
    
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))
    content_id = Column(Integer, ForeignKey("contents.id"))
    score = Column(Float)  # Recommendation confidence score
    reason = Column(String)  # Why this was recommended
    created_at = Column(DateTime, default=datetime.utcnow)
    is_viewed = Column(Boolean, default=False)
