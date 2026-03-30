import React, { useState, useEffect } from 'react';
import axios from 'axios';

function ContentLibrary({ token }) {
  const [content, setContent] = useState([]);
  const [filteredContent, setFilteredContent] = useState([]);
  const [topicFilter, setTopicFilter] = useState('all');
  const [typeFilter, setTypeFilter] = useState('all');
  const [loading, setLoading] = useState(true);
  const [selectedContent, setSelectedContent] = useState(null);
  const [quizAnswers, setQuizAnswers] = useState({});
  const [quizSubmitted, setQuizSubmitted] = useState(false);
  const [quizScore, setQuizScore] = useState(null);
  const [quizResults, setQuizResults] = useState([]);

  useEffect(() => {
    fetchContent();
  }, []);

  useEffect(() => {
    filterContent();
  }, [content, topicFilter, typeFilter]);

  const fetchContent = async () => {
    try {
      const response = await axios.get('http://localhost:8000/content');
      setContent(response.data);
      setFilteredContent(response.data);
    } catch (error) {
      console.error('Error fetching content:', error);
    } finally {
      setLoading(false);
    }
  };

  const filterContent = () => {
    let filtered = content;
    
    if (topicFilter !== 'all') {
      filtered = filtered.filter(c => c.topic === topicFilter);
    }
    
    if (typeFilter !== 'all') {
      filtered = filtered.filter(c => c.content_type === typeFilter);
    }
    
    setFilteredContent(filtered);
  };

  const handleContentClick = (item) => {
    setSelectedContent(item);
    setQuizAnswers({});
    setQuizSubmitted(false);
    setQuizScore(null);
    setQuizResults([]);
  };

  const handleAnswerChange = (questionIndex, answer) => {
    setQuizAnswers({
      ...quizAnswers,
      [questionIndex]: answer
    });
  };

  const handleSubmitQuiz = async () => {
    if (!selectedContent || !selectedContent.content_data?.questions) return;
    
    const questions = selectedContent.content_data.questions;
    let correctCount = 0;
    const results = [];
    
    questions.forEach((q, index) => {
      const isCorrect = quizAnswers[index] === q.correct_answer;
      if (isCorrect) correctCount++;
      
      results.push({
        questionIndex: index,
        isCorrect: isCorrect,
        userAnswer: quizAnswers[index],
        correctAnswer: q.correct_answer,
        explanation: q.explanation || ''
      });
    });
    
    const score = correctCount / questions.length;
    setQuizScore(score);
    setQuizResults(results);
    setQuizSubmitted(true);
    
    // Submit to backend
    try {
      await axios.post(
        'http://localhost:8000/quiz-attempt',
        {
          content_id: selectedContent.id,
          score: score,
          time_taken: 300,
          answers: quizAnswers
        },
        {
          headers: { Authorization: `Bearer ${token}` }
        }
      );
      
      alert(`Quiz submitted! Your score: ${(score * 100).toFixed(0)}%\n\nYour skills have been updated!`);
    } catch (error) {
      console.error('Error submitting quiz:', error);
      alert(`Quiz completed! Your score: ${(score * 100).toFixed(0)}%`);
    }
  };

  const renderLessonContent = (lesson) => {
    return (
      <div style={{ padding: '2rem', lineHeight: '1.8' }}>
        <div 
          style={{ 
            whiteSpace: 'pre-wrap',
            fontFamily: 'Georgia, serif',
            fontSize: '1.1rem'
          }}
          dangerouslySetInnerHTML={{ 
            __html: lesson.content_data?.lesson_text?.replace(/\n/g, '<br/>') || 'Content coming soon...' 
          }}
        />
      </div>
    );
  };

  const renderVideoContent = (video) => {
    return (
      <div style={{ padding: '2rem' }}>
        {video.content_url ? (
          <>
            <div style={{ 
              position: 'relative', 
              paddingBottom: '56.25%', 
              height: 0, 
              overflow: 'hidden',
              borderRadius: '8px',
              marginBottom: '1.5rem'
            }}>
              <iframe
                style={{
                  position: 'absolute',
                  top: 0,
                  left: 0,
                  width: '100%',
                  height: '100%'
                }}
                src={video.content_url}
                title={video.title}
                frameBorder="0"
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                allowFullScreen
              />
            </div>
            {video.content_data && (
              <div style={{ 
                background: '#f8f9fa', 
                padding: '1.5rem', 
                borderRadius: '8px' 
              }}>
                <h4 style={{ marginBottom: '1rem' }}>Video Details:</h4>
                {video.content_data.duration && (
                  <p><strong>Duration:</strong> {video.content_data.duration}</p>
                )}
                {video.content_data.instructor && (
                  <p><strong>Instructor:</strong> {video.content_data.instructor}</p>
                )}
                {video.content_data.topics_covered && (
                  <div>
                    <strong>Topics Covered:</strong>
                    <ul style={{ marginTop: '0.5rem' }}>
                      {video.content_data.topics_covered.map((topic, i) => (
                        <li key={i}>{topic}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </>
        ) : (
          <p>Video content will be available soon!</p>
        )}
      </div>
    );
  };

  const renderQuizContent = (quiz) => {
    if (!quiz.content_data?.questions) {
      return <p>Quiz questions will be available soon!</p>;
    }

    const questions = quiz.content_data.questions;
    const allAnswered = questions.every((_, index) => quizAnswers[index] !== undefined);

    return (
      <div style={{ marginTop: '2rem' }}>
        <h3 style={{ marginBottom: '1.5rem' }}>Quiz Questions:</h3>
        
        {questions.map((question, index) => {
          const result = quizResults.find(r => r.questionIndex === index);
          
          return (
            <div key={index} style={{
              background: quizSubmitted && result 
                ? (result.isCorrect ? '#d4edda' : '#f8d7da')
                : '#f8f9fa',
              padding: '1.5rem',
              marginBottom: '1.5rem',
              borderRadius: '8px',
              border: quizSubmitted && result
                ? (result.isCorrect ? '2px solid #28a745' : '2px solid #dc3545')
                : '1px solid #dee2e6'
            }}>
              <p style={{ fontWeight: '600', marginBottom: '1rem', fontSize: '1.05rem' }}>
                {index + 1}. {question.question}
              </p>
              
              {question.options.map((option, optIndex) => (
                <div key={optIndex} style={{ marginBottom: '0.5rem' }}>
                  <label style={{ 
                    display: 'flex', 
                    alignItems: 'center', 
                    cursor: quizSubmitted ? 'default' : 'pointer',
                    padding: '0.5rem',
                    borderRadius: '4px',
                    background: quizSubmitted && option === question.correct_answer 
                      ? 'rgba(40, 167, 69, 0.2)' 
                      : 'transparent'
                  }}>
                    <input
                      type="radio"
                      name={`question-${index}`}
                      value={option}
                      checked={quizAnswers[index] === option}
                      onChange={() => handleAnswerChange(index, option)}
                      disabled={quizSubmitted}
                      style={{ marginRight: '0.8rem' }}
                    />
                    <span style={{ 
                      fontWeight: quizSubmitted && option === question.correct_answer ? '600' : '400'
                    }}>
                      {option}
                      {quizSubmitted && option === question.correct_answer && ' ✓'}
                    </span>
                  </label>
                </div>
              ))}
              
              {quizSubmitted && result && (
                <div style={{
                  marginTop: '1rem',
                  padding: '0.75rem',
                  background: result.isCorrect ? '#d4edda' : '#fff3cd',
                  borderRadius: '4px',
                  fontSize: '0.95rem'
                }}>
                  {result.isCorrect ? (
                    <strong style={{ color: '#155724' }}>✓ Correct!</strong>
                  ) : (
                    <>
                      <strong style={{ color: '#856404' }}>✗ Incorrect.</strong>
                      <br />
                      <span>Correct answer: <strong>{result.correctAnswer}</strong></span>
                    </>
                  )}
                  {question.explanation && (
                    <div style={{ marginTop: '0.5rem', fontStyle: 'italic' }}>
                      💡 {question.explanation}
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
        
        {!quizSubmitted && (
          <button
            onClick={handleSubmitQuiz}
            className="btn-primary"
            style={{ marginTop: '1rem' }}
            disabled={!allAnswered}
          >
            {allAnswered ? 'Submit Quiz' : `Answer all questions (${Object.keys(quizAnswers).length}/${questions.length})`}
          </button>
        )}

        {quizSubmitted && (
          <div style={{
            marginTop: '2rem',
            padding: '1.5rem',
            background: quizScore >= 0.6 ? '#d4edda' : '#f8d7da',
            borderRadius: '8px',
            textAlign: 'center'
          }}>
            <h3 style={{ 
              color: quizScore >= 0.6 ? '#155724' : '#721c24',
              marginBottom: '1rem'
            }}>
              Your Score: {(quizScore * 100).toFixed(0)}%
            </h3>
            <p style={{ fontSize: '1.1rem' }}>
              {quizScore >= 0.6 
                ? '🎉 Great job! You passed!' 
                : '💪 Keep practicing! You can do better!'}
            </p>
            <p style={{ marginTop: '0.5rem', fontSize: '0.95rem' }}>
              Correct answers: {quizResults.filter(r => r.isCorrect).length} / {questions.length}
            </p>
          </div>
        )}
      </div>
    );
  };

  const topics = [...new Set(content.map(c => c.topic))];
  const types = [...new Set(content.map(c => c.content_type))];

  if (loading) {
    return <div className="loading">Loading content...</div>;
  }

  return (
    <div>
      <h1 style={{ color: 'white', marginBottom: '2rem' }}>Content Library 📚</h1>

      {!selectedContent ? (
        <>
          {/* Filters */}
          <div className="card">
            <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
              <div className="form-group" style={{ flex: '1', minWidth: '200px' }}>
                <label>Filter by Topic</label>
                <select value={topicFilter} onChange={(e) => setTopicFilter(e.target.value)}>
                  <option value="all">All Topics</option>
                  {topics.map(topic => (
                    <option key={topic} value={topic}>{topic}</option>
                  ))}
                </select>
              </div>
              
              <div className="form-group" style={{ flex: '1', minWidth: '200px' }}>
                <label>Filter by Type</label>
                <select value={typeFilter} onChange={(e) => setTypeFilter(e.target.value)}>
                  <option value="all">All Types</option>
                  {types.map(type => (
                    <option key={type} value={type}>{type}</option>
                  ))}
                </select>
              </div>
            </div>
          </div>

          {/* Content Grid */}
          <div className="content-list">
            {filteredContent.map(item => (
              <div
                key={item.id}
                className="content-item"
                onClick={() => handleContentClick(item)}
              >
                <div style={{ 
                  fontSize: '2rem', 
                  marginBottom: '0.5rem' 
                }}>
                  {item.content_type === 'video' ? '🎥' : 
                   item.content_type === 'quiz' ? '📝' : '📖'}
                </div>
                <h3>{item.title}</h3>
                <p>{item.description}</p>
                <div style={{ marginTop: '1rem' }}>
                  <span className={`difficulty ${getDifficultyLabel(item.difficulty_level)}`}>
                    {getDifficultyLabel(item.difficulty_level).toUpperCase()}
                  </span>
                  <span style={{
                    marginLeft: '0.5rem',
                    padding: '0.25rem 0.75rem',
                    background: '#e3f2fd',
                    borderRadius: '15px',
                    fontSize: '0.8rem'
                  }}>
                    {item.content_type}
                  </span>
                </div>
                <div style={{ marginTop: '0.5rem', fontSize: '0.85rem', color: '#666' }}>
                  Topic: {item.topic}
                </div>
              </div>
            ))}
          </div>

          {filteredContent.length === 0 && (
            <div className="card">
              <p>No content found matching your filters.</p>
            </div>
          )}
        </>
      ) : (
        /* Content Detail View */
        <div className="card">
          <button 
            onClick={() => setSelectedContent(null)}
            className="btn-secondary"
            style={{ marginBottom: '1rem' }}
          >
            ← Back to Library
          </button>
          
          <div style={{ 
            fontSize: '2.5rem', 
            marginBottom: '0.5rem' 
          }}>
            {selectedContent.content_type === 'video' ? '🎥' : 
             selectedContent.content_type === 'quiz' ? '📝' : '📖'}
          </div>
          
          <h2>{selectedContent.title}</h2>
          <p style={{ marginTop: '1rem' }}>{selectedContent.description}</p>
          
          <div style={{ marginTop: '1rem' }}>
            <span className={`difficulty ${getDifficultyLabel(selectedContent.difficulty_level)}`}>
              {getDifficultyLabel(selectedContent.difficulty_level).toUpperCase()}
            </span>
            <span style={{ marginLeft: '1rem', color: '#666' }}>
              Topic: {selectedContent.topic}
            </span>
            <span style={{ marginLeft: '1rem', color: '#666' }}>
              Type: {selectedContent.content_type}
            </span>
          </div>

          <hr style={{ margin: '1.5rem 0', border: 'none', borderTop: '1px solid #dee2e6' }} />

          {/* Render content based on type */}
          {selectedContent.content_type === 'lesson' && renderLessonContent(selectedContent)}
          {selectedContent.content_type === 'video' && renderVideoContent(selectedContent)}
          {selectedContent.content_type === 'quiz' && renderQuizContent(selectedContent)}
        </div>
      )}
    </div>
  );
}

function getDifficultyLabel(level) {
  if (level < 0.33) return 'easy';
  if (level < 0.67) return 'medium';
  return 'hard';
}

export default ContentLibrary;
