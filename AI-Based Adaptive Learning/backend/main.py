from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime

from database import get_db, init_db
from models import User, StudentProfile, Content, QuizAttempt, LearningPath, Recommendation
from auth import (
    verify_password, get_password_hash, create_access_token, 
    decode_access_token, Token
)
from ai_engine import ai_engine

app = FastAPI(title="Adaptive Learning Platform API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Pydantic schemas
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str
    full_name: str
    role: str = "student"

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    full_name: str
    role: str
    
    class Config:
        from_attributes = True

class StudentProfileCreate(BaseModel):
    learning_style: str
    interests: List[str]
    prior_knowledge: dict

class StudentProfileResponse(BaseModel):
    id: int
    user_id: int
    learning_style: str
    skill_levels: dict
    interests: List[str]
    
    class Config:
        from_attributes = True

class ContentCreate(BaseModel):
    title: str
    description: str
    content_type: str
    topic: str
    difficulty_level: float
    content_url: Optional[str] = None
    content_data: Optional[dict] = None
    prerequisites: List[str] = []
    tags: List[str] = []

class ContentResponse(BaseModel):
    id: int
    title: str
    description: str
    content_type: str
    topic: str
    difficulty_level: float
    tags: List[str]
    
    class Config:
        from_attributes = True

class QuizAttemptCreate(BaseModel):
    content_id: int
    score: float
    time_taken: int
    answers: dict

class QuizAttemptResponse(BaseModel):
    id: int
    student_id: int
    content_id: int
    score: float
    time_taken: int
    attempted_at: datetime
    
    class Config:
        from_attributes = True

class RecommendationResponse(BaseModel):
    content: ContentResponse
    score: float
    reason: str
    
    class Config:
        from_attributes = True


# Helper functions
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """Get current authenticated user"""
    email = decode_access_token(token)
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# Routes
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()
    print("✅ Database initialized successfully!")


@app.post("/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user exists
    existing_user = db.query(User).filter(
        (User.email == user.email) | (User.username == user.username)
    ).first()
    
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")
    
    # Create new user
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password,
        full_name=user.full_name,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Create student profile if role is student
    if user.role == "student":
        profile = StudentProfile(
            user_id=db_user.id,
            learning_style="visual",
            skill_levels={},
            interests=[],
            prior_knowledge={}
        )
        db.add(profile)
        db.commit()
    
    return db_user


@app.post("/token", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login and get access token"""
    user = db.query(User).filter(User.email == form_data.username).first()
    
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )
    
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user


@app.post("/profile", response_model=StudentProfileResponse)
def create_student_profile(
    profile_data: StudentProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create or update student profile"""
    profile = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()
    
    if profile:
        # Update existing profile
        profile.learning_style = profile_data.learning_style
        profile.interests = profile_data.interests
        profile.prior_knowledge = profile_data.prior_knowledge
    else:
        # Create new profile
        profile = StudentProfile(
            user_id=current_user.id,
            learning_style=profile_data.learning_style,
            skill_levels={},
            interests=profile_data.interests,
            prior_knowledge=profile_data.prior_knowledge
        )
        db.add(profile)
    
    db.commit()
    db.refresh(profile)
    return profile


@app.get("/profile", response_model=StudentProfileResponse)
def get_student_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get student profile"""
    profile = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    return profile


@app.post("/content", response_model=ContentResponse)
def create_content(
    content: ContentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create new content (teachers/admins only)"""
    if current_user.role not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    db_content = Content(**content.dict())
    db.add(db_content)
    db.commit()
    db.refresh(db_content)
    return db_content


@app.get("/content", response_model=List[ContentResponse])
def get_all_content(
    topic: Optional[str] = None,
    content_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all content with optional filters"""
    query = db.query(Content)
    
    if topic:
        query = query.filter(Content.topic == topic)
    if content_type:
        query = query.filter(Content.content_type == content_type)
    
    return query.all()


@app.get("/content/{content_id}", response_model=ContentResponse)
def get_content(content_id: int, db: Session = Depends(get_db)):
    """Get specific content by ID"""
    content = db.query(Content).filter(Content.id == content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    return content


@app.post("/quiz-attempt", response_model=QuizAttemptResponse)
def submit_quiz_attempt(
    attempt: QuizAttemptCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit a quiz attempt and update student profile"""
    # Get content to extract topic
    content = db.query(Content).filter(Content.id == attempt.content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    # Create quiz attempt
    db_attempt = QuizAttempt(
        student_id=current_user.id,
        content_id=attempt.content_id,
        score=attempt.score,
        time_taken=attempt.time_taken,
        answers=attempt.answers
    )
    db.add(db_attempt)
    db.commit()
    db.refresh(db_attempt)
    
    # Update student profile based on performance
    profile = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()
    
    if profile:
        quiz_data = {
            'topic': content.topic,
            'score': attempt.score,
            'attempted_at': datetime.utcnow().isoformat()
        }
        
        profile_dict = {
            'skill_levels': profile.skill_levels or {},
            'performance_history': profile.performance_history or []
        }
        
        updated_profile = ai_engine.update_student_skills(profile_dict, quiz_data)
        profile.skill_levels = updated_profile['skill_levels']
        profile.performance_history = updated_profile['performance_history']
        
        db.commit()
    
    return db_attempt


@app.get("/recommendations")
def get_recommendations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get personalized content recommendations"""
    # Get student profile
    profile = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    # Get all students for collaborative filtering
    all_students = db.query(StudentProfile).all()
    student_profiles = [{
        'id': s.user_id,
        'skill_levels': s.skill_levels or {},
        'interests': s.interests or []
    } for s in all_students]
    
    # Get quiz attempts
    quiz_attempts = db.query(QuizAttempt).all()
    attempts_data = [{
        'student_id': a.student_id,
        'content_id': a.content_id,
        'score': a.score
    } for a in quiz_attempts]
    
    # Get all content
    all_content = db.query(Content).all()
    content_data = [{
        'id': c.id,
        'topic': c.topic,
        'difficulty_level': c.difficulty_level,
        'content_type': c.content_type
    } for c in all_content]
    
    # Get recommendations from AI engine
    current_profile = {
        'skill_levels': profile.skill_levels or {},
        'interests': profile.interests or []
    }
    
    recommended_ids = ai_engine.recommend_content_collaborative(
        current_user.id,
        current_profile,
        student_profiles,
        attempts_data,
        content_data
    )
    
    # Fetch content details
    recommendations = []
    for content_id, score in recommended_ids[:10]:
        content = db.query(Content).filter(Content.id == content_id).first()
        if content:
            recommendations.append({
                'content': content,
                'score': score,
                'reason': 'Based on similar students performance'
            })
    
    return recommendations


@app.get("/learning-path")
def get_learning_path(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate personalized learning path"""
    # Get student profile
    profile = db.query(StudentProfile).filter(
        StudentProfile.user_id == current_user.id
    ).first()
    
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    # Get quiz history to identify weak topics
    quiz_attempts = db.query(QuizAttempt).filter(
        QuizAttempt.student_id == current_user.id
    ).all()
    
    quiz_history = []
    for attempt in quiz_attempts:
        content = db.query(Content).filter(Content.id == attempt.content_id).first()
        if content:
            quiz_history.append({
                'topic': content.topic,
                'score': attempt.score
            })
    
    # Predict weak topics
    profile_dict = {
        'skill_levels': profile.skill_levels or {},
        'interests': profile.interests or []
    }
    weak_topics = ai_engine.predict_weak_topics(profile_dict, quiz_history)
    
    # Get all available content
    all_content = db.query(Content).all()
    content_data = [{
        'id': c.id,
        'topic': c.topic,
        'difficulty_level': c.difficulty_level,
        'prerequisites': c.prerequisites or []
    } for c in all_content]
    
    # Generate learning path
    path_ids = ai_engine.generate_learning_path(profile_dict, content_data, weak_topics)
    
    # Save learning path
    learning_path = LearningPath(
        student_id=current_user.id,
        content_sequence=path_ids[:20],  # Limit to 20 items
        current_position=0,
        is_active=True
    )
    db.add(learning_path)
    db.commit()
    
    # Fetch content details
    path_content = []
    for content_id in path_ids[:20]:
        content = db.query(Content).filter(Content.id == content_id).first()
        if content:
            path_content.append(content)
    
    return {
        'learning_path': path_content,
        'weak_topics': weak_topics,
        'total_items': len(path_content)
    }


@app.get("/analytics/student/{student_id}")
def get_student_analytics(
    student_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get analytics for a student (for teachers/admins)"""
    if current_user.role not in ["teacher", "admin"] and current_user.id != student_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Get student profile
    profile = db.query(StudentProfile).filter(
        StudentProfile.user_id == student_id
    ).first()
    
    # Get quiz attempts
    attempts = db.query(QuizAttempt).filter(
        QuizAttempt.student_id == student_id
    ).all()
    
    # Calculate statistics
    total_attempts = len(attempts)
    avg_score = sum(a.score for a in attempts) / total_attempts if total_attempts > 0 else 0
    avg_time = sum(a.time_taken for a in attempts) / total_attempts if total_attempts > 0 else 0
    
    # Topic-wise performance
    topic_performance = {}
    for attempt in attempts:
        content = db.query(Content).filter(Content.id == attempt.content_id).first()
        if content:
            topic = content.topic
            if topic not in topic_performance:
                topic_performance[topic] = {'scores': [], 'count': 0}
            topic_performance[topic]['scores'].append(attempt.score)
            topic_performance[topic]['count'] += 1
    
    # Calculate average per topic
    for topic in topic_performance:
        scores = topic_performance[topic]['scores']
        topic_performance[topic]['average'] = sum(scores) / len(scores)
    
    return {
        'student_id': student_id,
        'total_attempts': total_attempts,
        'average_score': round(avg_score, 2),
        'average_time': round(avg_time, 2),
        'skill_levels': profile.skill_levels if profile else {},
        'topic_performance': topic_performance,
        'learning_style': profile.learning_style if profile else None
    }


@app.get("/")
def root():
    """Health check endpoint"""
    return {"message": "Adaptive Learning Platform API is running! 🚀"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
