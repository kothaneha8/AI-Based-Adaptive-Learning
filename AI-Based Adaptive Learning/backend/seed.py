import asyncio
from sqlalchemy.orm import Session
from database import SessionLocal, init_db
from models import Content, User, StudentProfile
from auth import get_password_hash

def seed_database():
    """Seed database with sample content and users"""
    
    # Initialize database
    init_db()
    db = SessionLocal()
    
    try:
        # Check if content already exists
        existing_content = db.query(Content).first()
        if existing_content:
            print("⚠️  Database already contains content. Skipping seed.")
            return
        
        print("🌱 Seeding database with sample content...")
        
        # Sample content - Mathematics
        math_contents = [
            {
                "title": "Introduction to Algebra",
                "description": "Learn the basics of algebra including variables, expressions, and equations.",
                "content_type": "lesson",
                "topic": "mathematics",
                "difficulty_level": 0.2,
                "content_data": {
                    "lesson_text": """
# Introduction to Algebra

## What is Algebra?
Algebra is a branch of mathematics that uses letters and symbols to represent numbers and quantities in formulas and equations.

## Key Concepts:

### 1. Variables
A variable is a symbol (usually a letter) that represents an unknown number.
Example: In the equation x + 5 = 10, 'x' is a variable.

### 2. Expressions
An algebraic expression combines numbers, variables, and operations.
Examples:
- 2x + 3
- 5y - 7
- 3a + 2b - 4

### 3. Equations
An equation states that two expressions are equal.
Examples:
- x + 5 = 10
- 2y = 14
- 3a - 2 = 13

## Basic Operations:

### Addition and Subtraction
- Like terms can be combined: 3x + 2x = 5x
- Unlike terms cannot be combined: 3x + 2y (stays as is)

### Solving Simple Equations
To solve x + 5 = 10:
1. Subtract 5 from both sides
2. x + 5 - 5 = 10 - 5
3. x = 5

## Practice Examples:
1. Simplify: 4x + 3x = 7x ✓
2. Solve: x + 3 = 8, Answer: x = 5 ✓
3. Combine: 2a + 3a + 4 = 5a + 4 ✓

Remember: What you do to one side, do to the other!
                    """
                },
                "tags": ["algebra", "beginner", "fundamentals"]
            },
            {
                "title": "Algebra Video Tutorial",
                "description": "Comprehensive video lesson on algebraic basics",
                "content_type": "video",
                "topic": "mathematics",
                "difficulty_level": 0.2,
                "content_url": "https://www.youtube.com/embed/NybHckSEQBI",
                "content_data": {
                    "duration": "15:30",
                    "instructor": "Khan Academy",
                    "topics_covered": ["Variables", "Expressions", "Basic Equations"]
                },
                "tags": ["algebra", "video", "beginner"]
            },
            {
                "title": "Linear Equations Quiz",
                "description": "Test your understanding of linear equations.",
                "content_type": "quiz",
                "topic": "mathematics",
                "difficulty_level": 0.3,
                "content_data": {
                    "questions": [
                        {
                            "question": "What is the value of x in: 2x + 5 = 15?",
                            "options": ["3", "5", "7", "10"],
                            "correct_answer": "5",
                            "explanation": "2x + 5 = 15, subtract 5: 2x = 10, divide by 2: x = 5"
                        },
                        {
                            "question": "Simplify: 3x + 2x",
                            "options": ["5x", "6x", "5x²", "3x²"],
                            "correct_answer": "5x",
                            "explanation": "Combine like terms: 3x + 2x = 5x"
                        },
                        {
                            "question": "If y = 2x + 3 and x = 4, what is y?",
                            "options": ["7", "9", "11", "13"],
                            "correct_answer": "11",
                            "explanation": "Substitute x = 4: y = 2(4) + 3 = 8 + 3 = 11"
                        },
                        {
                            "question": "Solve for x: x - 7 = 12",
                            "options": ["5", "19", "-5", "7"],
                            "correct_answer": "19",
                            "explanation": "Add 7 to both sides: x = 12 + 7 = 19"
                        },
                        {
                            "question": "What is 5(x + 2) when expanded?",
                            "options": ["5x + 2", "5x + 10", "5x + 7", "x + 10"],
                            "correct_answer": "5x + 10",
                            "explanation": "Distribute 5: 5×x + 5×2 = 5x + 10"
                        }
                    ],
                    "passing_score": 0.6,
                    "time_limit": 600
                },
                "tags": ["algebra", "quiz", "equations"]
            },
            {
                "title": "Quadratic Equations",
                "description": "Master quadratic equations and the quadratic formula.",
                "content_type": "lesson",
                "topic": "mathematics",
                "difficulty_level": 0.6,
                "content_data": {
                    "lesson_text": """
# Quadratic Equations

## What is a Quadratic Equation?
A quadratic equation is an equation of the form: ax² + bx + c = 0

## The Quadratic Formula:
x = [-b ± √(b² - 4ac)] / 2a

## Example:
Solve: x² + 5x + 6 = 0

Here: a = 1, b = 5, c = 6

x = [-5 ± √(25 - 24)] / 2
x = [-5 ± 1] / 2
x = -2 or x = -3

## Factoring Method:
x² + 5x + 6 = 0
(x + 2)(x + 3) = 0
x = -2 or x = -3

Practice solving quadratic equations!
                    """
                },
                "prerequisites": ["algebra"],
                "tags": ["algebra", "intermediate", "quadratic"]
            },
            {
                "title": "Calculus Introduction Video",
                "description": "Introduction to derivatives and integrals",
                "content_type": "video",
                "topic": "mathematics",
                "difficulty_level": 0.9,
                "content_url": "https://www.youtube.com/embed/WUvTyaaNkzM",
                "content_data": {
                    "duration": "20:45",
                    "instructor": "3Blue1Brown",
                    "topics_covered": ["Derivatives", "Limits", "Integrals"]
                },
                "prerequisites": ["algebra", "trigonometry"],
                "tags": ["calculus", "advanced", "video"]
            }
        ]
        
        # Sample content - Science
        science_contents = [
            {
                "title": "Introduction to Physics",
                "description": "Learn about motion, forces, and energy.",
                "content_type": "lesson",
                "topic": "physics",
                "difficulty_level": 0.3,
                "content_data": {
                    "lesson_text": """
# Introduction to Physics

## What is Physics?
Physics is the study of matter, energy, and their interactions.

## Key Concepts:

### 1. Motion
- Displacement: Change in position
- Velocity: Speed with direction
- Acceleration: Rate of change of velocity

### 2. Newton's Laws
1. Object at rest stays at rest (Inertia)
2. F = ma (Force equals mass times acceleration)
3. Action-Reaction pairs

### 3. Energy
- Kinetic Energy: KE = ½mv²
- Potential Energy: PE = mgh
- Conservation of Energy

## Example Problems:
1. If F = 10N and m = 2kg, find acceleration
   a = F/m = 10/2 = 5 m/s²

2. Calculate KE: m = 5kg, v = 10m/s
   KE = ½(5)(10²) = 250 J

Study these concepts well!
                    """
                },
                "tags": ["physics", "beginner", "mechanics"]
            },
            {
                "title": "Physics Video - Newton's Laws",
                "description": "Complete guide to Newton's three laws of motion",
                "content_type": "video",
                "topic": "physics",
                "difficulty_level": 0.4,
                "content_url": "https://www.youtube.com/embed/kKKM8Y-u7ds",
                "content_data": {
                    "duration": "12:20",
                    "instructor": "Crash Course Physics",
                    "topics_covered": ["Newton's Laws", "Force", "Motion"]
                },
                "tags": ["physics", "video", "newton"]
            },
            {
                "title": "Newton's Laws Quiz",
                "description": "Test your knowledge of Newton's three laws of motion.",
                "content_type": "quiz",
                "topic": "physics",
                "difficulty_level": 0.4,
                "content_data": {
                    "questions": [
                        {
                            "question": "What is Newton's First Law?",
                            "options": [
                                "F = ma",
                                "An object in motion stays in motion unless acted upon",
                                "Action equals reaction",
                                "Energy cannot be created or destroyed"
                            ],
                            "correct_answer": "An object in motion stays in motion unless acted upon",
                            "explanation": "Newton's First Law is the Law of Inertia"
                        },
                        {
                            "question": "If force is doubled and mass stays same, acceleration will:",
                            "options": ["Double", "Halve", "Stay same", "Quadruple"],
                            "correct_answer": "Double",
                            "explanation": "From F=ma, if F doubles and m is constant, a must double"
                        },
                        {
                            "question": "A 10kg object accelerates at 5m/s². What is the force?",
                            "options": ["2N", "15N", "50N", "500N"],
                            "correct_answer": "50N",
                            "explanation": "F = ma = 10 × 5 = 50N"
                        }
                    ],
                    "passing_score": 0.6,
                    "time_limit": 300
                },
                "tags": ["physics", "quiz", "mechanics"]
            },
            {
                "title": "Chemistry Basics",
                "description": "Introduction to atoms, molecules, and chemical reactions.",
                "content_type": "lesson",
                "topic": "chemistry",
                "difficulty_level": 0.2,
                "content_data": {
                    "lesson_text": """
# Chemistry Basics

## Atoms and Elements

### What is an Atom?
- Smallest unit of matter
- Made of protons, neutrons, and electrons
- Protons (+), Electrons (-), Neutrons (neutral)

### Elements
- Pure substances made of one type of atom
- 118 elements in Periodic Table
- Examples: Hydrogen (H), Oxygen (O), Carbon (C)

## Molecules and Compounds

### Molecules
- Two or more atoms bonded together
- H₂ (Hydrogen molecule), O₂ (Oxygen molecule)

### Compounds
- Molecules with different types of atoms
- H₂O (Water), CO₂ (Carbon dioxide)

## Chemical Reactions
- Reactants → Products
- Example: 2H₂ + O₂ → 2H₂O
- Mass is conserved!

Remember: Everything is made of atoms!
                    """
                },
                "tags": ["chemistry", "beginner", "atoms"]
            },
            {
                "title": "Periodic Table Video",
                "description": "Learn about elements, groups, and periodic trends",
                "content_type": "video",
                "topic": "chemistry",
                "difficulty_level": 0.5,
                "content_url": "https://www.youtube.com/embed/fPnwBITSmgU",
                "content_data": {
                    "duration": "11:15",
                    "instructor": "TED-Ed",
                    "topics_covered": ["Periodic Table", "Elements", "Properties"]
                },
                "tags": ["chemistry", "intermediate", "elements", "video"]
            }
        ]
        
        # Sample content - Programming
        programming_contents = [
            {
                "title": "Python Basics",
                "description": "Learn Python syntax, variables, and data types.",
                "content_type": "lesson",
                "topic": "programming",
                "difficulty_level": 0.2,
                "content_data": {
                    "lesson_text": """
# Python Programming Basics

## Introduction to Python
Python is a high-level, easy-to-learn programming language.

## Variables and Data Types

### Variables
```python
name = "John"
age = 25
height = 5.9
is_student = True
```

### Data Types
- **String**: Text data ("Hello")
- **Integer**: Whole numbers (10, -5)
- **Float**: Decimal numbers (3.14, -2.5)
- **Boolean**: True or False

## Basic Operations

### Arithmetic
```python
x = 10 + 5    # Addition: 15
y = 10 - 3    # Subtraction: 7
z = 4 * 3     # Multiplication: 12
w = 15 / 3    # Division: 5.0
```

### String Operations
```python
greeting = "Hello" + " " + "World"  # "Hello World"
repeated = "Ha" * 3                  # "HaHaHa"
```

## Input/Output
```python
name = input("Enter your name: ")
print("Hello, " + name)
```

Practice coding every day!
                    """
                },
                "tags": ["python", "beginner", "coding"]
            },
            {
                "title": "Python Tutorial Video",
                "description": "Complete Python basics for beginners",
                "content_type": "video",
                "topic": "programming",
                "difficulty_level": 0.2,
                "content_url": "https://www.youtube.com/embed/rfscVS0vtbw",
                "content_data": {
                    "duration": "44:27",
                    "instructor": "Programming with Mosh",
                    "topics_covered": ["Variables", "Data Types", "Operations", "Input/Output"]
                },
                "tags": ["python", "video", "beginner"]
            },
            {
                "title": "Python Loops Quiz",
                "description": "Test your understanding of for and while loops.",
                "content_type": "quiz",
                "topic": "programming",
                "difficulty_level": 0.3,
                "content_data": {
                    "questions": [
                        {
                            "question": "What does 'range(5)' produce?",
                            "options": ["[0,1,2,3,4]", "[1,2,3,4,5]", "[0,1,2,3,4,5]", "[1,2,3,4]"],
                            "correct_answer": "[0,1,2,3,4]",
                            "explanation": "range(5) produces numbers from 0 to 4 (5 is not included)"
                        },
                        {
                            "question": "Which keyword is used to exit a loop?",
                            "options": ["exit", "break", "stop", "end"],
                            "correct_answer": "break",
                            "explanation": "The 'break' keyword exits a loop immediately"
                        },
                        {
                            "question": "What will this print? for i in range(3): print(i)",
                            "options": ["0 1 2", "1 2 3", "0 1 2 3", "1 2"],
                            "correct_answer": "0 1 2",
                            "explanation": "range(3) gives 0, 1, 2"
                        }
                    ],
                    "passing_score": 0.6,
                    "time_limit": 300
                },
                "tags": ["python", "quiz", "loops"]
            },
            {
                "title": "Data Structures in Python",
                "description": "Learn about lists, dictionaries, sets, and tuples.",
                "content_type": "lesson",
                "topic": "programming",
                "difficulty_level": 0.5,
                "content_data": {
                    "lesson_text": """
# Python Data Structures

## Lists
Ordered, mutable collections

```python
fruits = ["apple", "banana", "orange"]
fruits.append("mango")
print(fruits[0])  # "apple"
```

## Dictionaries
Key-value pairs

```python
student = {
    "name": "John",
    "age": 20,
    "grade": "A"
}
print(student["name"])  # "John"
```

## Sets
Unordered, unique elements

```python
numbers = {1, 2, 3, 3, 4}
print(numbers)  # {1, 2, 3, 4}
```

## Tuples
Immutable lists

```python
coordinates = (10, 20)
x, y = coordinates
```

## When to Use Each?
- **List**: Ordered collection you'll modify
- **Dictionary**: Store key-value data
- **Set**: Unique elements, no order needed
- **Tuple**: Data that shouldn't change

Practice with each data structure!
                    """
                },
                "prerequisites": ["python basics"],
                "tags": ["python", "intermediate", "data structures"]
            },
            {
                "title": "Data Structures Video Tutorial",
                "description": "Complete guide to Python data structures",
                "content_type": "video",
                "topic": "programming",
                "difficulty_level": 0.5,
                "content_url": "https://www.youtube.com/embed/R-HLU9Fl5ug",
                "content_data": {
                    "duration": "18:35",
                    "instructor": "Corey Schafer",
                    "topics_covered": ["Lists", "Dictionaries", "Sets", "Tuples"]
                },
                "prerequisites": ["python basics"],
                "tags": ["python", "intermediate", "video"]
            },
            {
                "title": "Machine Learning with Python",
                "description": "Introduction to ML algorithms and scikit-learn.",
                "content_type": "video",
                "topic": "programming",
                "difficulty_level": 0.8,
                "content_url": "https://www.youtube.com/embed/7eh4d6sabA0",
                "content_data": {
                    "duration": "58:35",
                    "instructor": "freeCodeCamp",
                    "topics_covered": ["ML Basics", "Scikit-learn", "Algorithms"]
                },
                "prerequisites": ["python basics", "data structures"],
                "tags": ["python", "advanced", "machine learning", "video"]
            }
        ]
        
        # Combine all content
        all_contents = math_contents + science_contents + programming_contents
        
        # Add content to database
        for content_data in all_contents:
            content = Content(**content_data)
            db.add(content)
        
        # Create a demo student user
        demo_user = User(
            email="student@demo.com",
            username="demo_student",
            hashed_password=get_password_hash("password123"),
            full_name="Demo Student",
            role="student"
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)
        
        # Create student profile
        demo_profile = StudentProfile(
            user_id=demo_user.id,
            learning_style="visual",
            skill_levels={
                "mathematics": 0.5,
                "physics": 0.4,
                "programming": 0.6
            },
            interests=["mathematics", "programming"],
            prior_knowledge={
                "algebra": "intermediate",
                "python": "beginner"
            }
        )
        db.add(demo_profile)
        
        # Create a demo teacher user
        demo_teacher = User(
            email="teacher@demo.com",
            username="demo_teacher",
            hashed_password=get_password_hash("password123"),
            full_name="Demo Teacher",
            role="teacher"
        )
        db.add(demo_teacher)
        
        db.commit()
        
        print(f"✅ Successfully seeded {len(all_contents)} content items!")
        print("\n📝 Demo Accounts Created:")
        print("   Student: student@demo.com / password123")
        print("   Teacher: teacher@demo.com / password123")
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
