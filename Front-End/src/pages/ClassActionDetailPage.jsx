import { useState, useEffect } from 'react'
import { SharedNavbar } from '../components/SharedNavbar'
import { useParams, useNavigate } from 'react-router'
import './ClassActionDetailPage.css'

export function ClassActionDetailPage() {
    const { id } = useParams()
    const navigate = useNavigate()
    const [username, setUsername] = useState('')
    const [userId, setUserId] = useState(null)
    const [classAction, setClassAction] = useState(null)
    const [loading, setLoading] = useState(true)
    const [showJoinModal, setShowJoinModal] = useState(false)
    const [joinData, setJoinData] = useState({
        statement: '',
        document: null
    })
    const [isJoining, setIsJoining] = useState(false)
    const [isMember, setIsMember] = useState(false)

    useEffect(() => {
        const storedUsername = localStorage.getItem('username')
        const storedUserId = localStorage.getItem('userId')
        if (storedUsername) setUsername(storedUsername)
        if (storedUserId) {
            setUserId(parseInt(storedUserId))
            fetchClassAction(parseInt(storedUserId))
        }
    }, [id])

    const fetchClassAction = async (uid) => {
        try {
            const response = await fetch(`http://localhost:8000/api/class-actions/${id}`)
            if (response.ok) {
                const data = await response.json()
                setClassAction(data)
                
                // Check if user is already a member
                const member = data.members?.find(m => m.user_id === uid)
                setIsMember(!!member)
            } else {
                alert('Class action not found')
                navigate('/class-actions')
            }
        } catch (error) {
            console.error('Error fetching class action:', error)
        } finally {
            setLoading(false)
        }
    }

    const handleJoin = async (e) => {
        e.preventDefault()
        setIsJoining(true)

        try {
            const formData = new FormData()
            formData.append('user_id', userId)
            if (joinData.statement) {
                formData.append('statement', joinData.statement)
            }
            if (joinData.document) {
                formData.append('document', joinData.document)
            }

            const response = await fetch(`http://localhost:8000/api/class-actions/${id}/join`, {
                method: 'POST',
                body: formData
            })

            if (response.ok) {
                alert('Successfully joined the class action!')
                setShowJoinModal(false)
                fetchClassAction(userId)
            } else {
                const errorData = await response.json()
                alert(errorData.detail || 'Failed to join class action')
            }
        } catch (error) {
            alert('Network error. Please try again.')
            console.error('Error:', error)
        } finally {
            setIsJoining(false)
        }
    }

    const handleClose = async () => {
        if (!window.confirm('Are you sure you want to close this class action to new members?')) {
            return
        }

        try {
            const response = await fetch(`http://localhost:8000/api/class-actions/${id}/close`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ user_id: userId })
            })

            if (response.ok) {
                alert('Class action closed to new members')
                fetchClassAction(userId)
            } else {
                const errorData = await response.json()
                alert(errorData.detail || 'Failed to close class action')
            }
        } catch (error) {
            alert('Network error. Please try again.')
        }
    }

    const formatDate = (dateStr) => {
        if (!dateStr) return 'Not scheduled'
        return new Date(dateStr).toLocaleDateString()
    }

    const formatDateTime = (dateStr) => {
        if (!dateStr) return 'N/A'
        return new Date(dateStr).toLocaleString()
    }

    if (loading) {
        return (
            <div className="class-action-detail-page">
                <SharedNavbar role="user" username={username} />
                <div className="loading-container">Loading...</div>
            </div>
        )
    }

    if (!classAction) {
        return null
    }

    const isCreator = classAction.creator_id === userId

    return (
        <div className="class-action-detail-page">
            <SharedNavbar role="user" username={username} />
            
            <div className="detail-container">
                <button className="back-btn" onClick={() => navigate('/class-actions')}>
                    ← Back to Class Actions
                </button>

                <div className="detail-header">
                    <div>
                        <h1>{classAction.title}</h1>
                        <p className="case-number">Case #{classAction.case_number}</p>
                    </div>
                    <div className="header-badges">
                        <span className={`status-badge ${classAction.status}`}>
                            {classAction.status}
                        </span>
                        {classAction.is_open ? (
                            <span className="open-badge">Open</span>
                        ) : (
                            <span className="closed-badge">Closed</span>
                        )}
                    </div>
                </div>

                <div className="detail-grid">
                    <div className="main-content">
                        <div className="section">
                            <h2>Description</h2>
                            <p>{classAction.description}</p>
                        </div>

                        {classAction.sections && (
                            <div className="section">
                                <h2>Legal Sections</h2>
                                <p>{classAction.sections}</p>
                            </div>
                        )}

                        <div className="section">
                            <h2>Members ({classAction.member_count})</h2>
                            <div className="members-list">
                                {classAction.members?.map(member => (
                                    <div key={member.id} className="member-card">
                                        <div className="member-info">
                                            <strong>User #{member.user_id}</strong>
                                            {member.user_id === classAction.creator_id && (
                                                <span className="creator-tag">Creator</span>
                                            )}
                                        </div>
                                        {member.statement && (
                                            <p className="member-statement">{member.statement}</p>
                                        )}
                                        {member.document_filename && (
                                            <p className="member-document">📎 {member.document_filename}</p>
                                        )}
                                        <p className="member-date">Joined: {formatDateTime(member.joined_at)}</p>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>

                    <div className="sidebar">
                        <div className="info-card">
                            <h3>Case Information</h3>
                            <div className="info-item">
                                <span className="label">Complexity:</span>
                                <span className="value">{classAction.complexity}</span>
                            </div>
                            <div className="info-item">
                                <span className="label">Filed:</span>
                                <span className="value">{formatDate(classAction.filed_at)}</span>
                            </div>
                            <div className="info-item">
                                <span className="label">Members:</span>
                                <span className="value">{classAction.member_count}</span>
                            </div>
                            {classAction.scheduled_date && (
                                <div className="info-item">
                                    <span className="label">Scheduled:</span>
                                    <span className="value">{formatDate(classAction.scheduled_date)}</span>
                                </div>
                            )}
                        </div>

                        <div className="actions-card">
                            {!isMember && classAction.is_open && (
                                <button 
                                    className="join-btn"
                                    onClick={() => setShowJoinModal(true)}
                                >
                                    Join This Class Action
                                </button>
                            )}
                            
                            {isMember && !isCreator && (
                                <div className="member-status">
                                    ✓ You are a member
                                </div>
                            )}
                            
                            {isCreator && classAction.is_open && (
                                <button 
                                    className="close-btn"
                                    onClick={handleClose}
                                >
                                    Close to New Members
                                </button>
                            )}
                            
                            {isCreator && (
                                <div className="creator-info">
                                    You created this class action
                                </div>
                            )}
                        </div>
                    </div>
                </div>
            </div>

            {showJoinModal && (
                <div className="modal-overlay" onClick={() => setShowJoinModal(false)}>
                    <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                        <h2>Join Class Action</h2>
                        <form onSubmit={handleJoin}>
                            <div className="form-group">
                                <label>Your Statement (Optional)</label>
                                <textarea
                                    value={joinData.statement}
                                    onChange={(e) => setJoinData({...joinData, statement: e.target.value})}
                                    placeholder="Explain why you're joining and how you're affected..."
                                    rows="4"
                                />
                            </div>
                            
                            <div className="form-group">
                                <label>Supporting Document (Optional)</label>
                                <input
                                    type="file"
                                    onChange={(e) => setJoinData({...joinData, document: e.target.files[0]})}
                                    accept=".pdf,.doc,.docx,.jpg,.jpeg,.png"
                                />
                            </div>
                            
                            <div className="modal-actions">
                                <button 
                                    type="button" 
                                    className="cancel-btn"
                                    onClick={() => setShowJoinModal(false)}
                                    disabled={isJoining}
                                >
                                    Cancel
                                </button>
                                <button 
                                    type="submit" 
                                    className="submit-btn"
                                    disabled={isJoining}
                                >
                                    {isJoining ? 'Joining...' : 'Join'}
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    )
}
