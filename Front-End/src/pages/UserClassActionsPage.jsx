import { useState, useEffect } from 'react'
import { SharedNavbar } from '../components/SharedNavbar'
import { Link } from 'react-router'
import './UserClassActionsPage.css'

export function UserClassActionsPage() {
    const [username, setUsername] = useState('')
    const [userId, setUserId] = useState(null)
    const [classActions, setClassActions] = useState([])
    const [myClassActions, setMyClassActions] = useState([])
    const [activeTab, setActiveTab] = useState('browse') // browse, my-cases, create
    const [loading, setLoading] = useState(false)

    useEffect(() => {
        const storedUsername = localStorage.getItem('username')
        const storedUserId = localStorage.getItem('userId')
        if (storedUsername) setUsername(storedUsername)
        if (storedUserId) {
            setUserId(parseInt(storedUserId))
            fetchClassActions()
            fetchMyClassActions(parseInt(storedUserId))
        }
    }, [])

    const fetchClassActions = async () => {
        setLoading(true)
        try {
            const response = await fetch('http://localhost:8000/api/class-actions/')
            if (response.ok) {
                const data = await response.json()
                setClassActions(data)
            }
        } catch (error) {
            console.error('Error fetching class actions:', error)
        }
        setLoading(false)
    }

    const fetchMyClassActions = async (uid) => {
        try {
            const response = await fetch(`http://localhost:8000/api/class-actions/user/${uid}/joined`)
            if (response.ok) {
                const data = await response.json()
                setMyClassActions(data)
            }
        } catch (error) {
            console.error('Error fetching my class actions:', error)
        }
    }

    const formatDate = (dateStr) => {
        if (!dateStr) return 'Not scheduled'
        return new Date(dateStr).toLocaleDateString()
    }

    const getStatusColor = (status) => {
        const colors = {
            pending: '#ffa500',
            scheduled: '#2196f3',
            in_progress: '#9c27b0',
            completed: '#4caf50',
            cancelled: '#f44336'
        }
        return colors[status] || '#666'
    }

    return (
        <div className="class-actions-page">
            <SharedNavbar role="user" username={username} />
            
            <div className="page-content">
                <div className="page-header">
                    <h1>Class Action Lawsuits</h1>
                    <p>Join forces with others facing similar legal issues</p>
                </div>

                <div className="tabs">
                    <button 
                        className={activeTab === 'browse' ? 'tab active' : 'tab'}
                        onClick={() => setActiveTab('browse')}
                    >
                        Browse All ({classActions.length})
                    </button>
                    <button 
                        className={activeTab === 'my-cases' ? 'tab active' : 'tab'}
                        onClick={() => setActiveTab('my-cases')}
                    >
                        My Cases ({myClassActions.length})
                    </button>
                    <button 
                        className={activeTab === 'create' ? 'tab active' : 'tab'}
                        onClick={() => setActiveTab('create')}
                    >
                        Create New
                    </button>
                </div>

                <div className="tab-content">
                    {activeTab === 'browse' && (
                        <div className="browse-section">
                            {loading ? (
                                <div className="loading">Loading class actions...</div>
                            ) : classActions.length === 0 ? (
                                <div className="no-data">
                                    <p>No class actions available yet.</p>
                                    <button 
                                        className="create-btn"
                                        onClick={() => setActiveTab('create')}
                                    >
                                        Create the First One
                                    </button>
                                </div>
                            ) : (
                                <div className="class-actions-grid">
                                    {classActions.map(ca => (
                                        <div key={ca.id} className="class-action-card">
                                            <div className="card-header">
                                                <h3>{ca.title}</h3>
                                                <span 
                                                    className="status-badge"
                                                    style={{ backgroundColor: getStatusColor(ca.status) }}
                                                >
                                                    {ca.status}
                                                </span>
                                            </div>
                                            <p className="case-number">Case #{ca.case_number}</p>
                                            <p className="description">{ca.description}</p>
                                            <div className="card-footer">
                                                <div className="info">
                                                    <span className="member-count">
                                                        👥 {ca.member_count} member{ca.member_count !== 1 ? 's' : ''}
                                                    </span>
                                                    <span className="complexity">{ca.complexity}</span>
                                                </div>
                                                <Link 
                                                    to={`/class-action/${ca.id}`}
                                                    className="view-btn"
                                                >
                                                    View Details
                                                </Link>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    )}

                    {activeTab === 'my-cases' && (
                        <div className="my-cases-section">
                            {myClassActions.length === 0 ? (
                                <div className="no-data">
                                    <p>You haven't joined any class actions yet.</p>
                                    <button 
                                        className="browse-btn"
                                        onClick={() => setActiveTab('browse')}
                                    >
                                        Browse Available Cases
                                    </button>
                                </div>
                            ) : (
                                <div className="class-actions-grid">
                                    {myClassActions.map(ca => (
                                        <div key={ca.id} className="class-action-card my-case">
                                            <div className="card-header">
                                                <h3>{ca.title}</h3>
                                                <span 
                                                    className="status-badge"
                                                    style={{ backgroundColor: getStatusColor(ca.status) }}
                                                >
                                                    {ca.status}
                                                </span>
                                            </div>
                                            <p className="case-number">Case #{ca.case_number}</p>
                                            <p className="description">{ca.description}</p>
                                            <div className="card-footer">
                                                <div className="info">
                                                    <span className="member-count">
                                                        👥 {ca.member_count} member{ca.member_count !== 1 ? 's' : ''}
                                                    </span>
                                                    {ca.creator_id === userId && (
                                                        <span className="creator-badge">Creator</span>
                                                    )}
                                                </div>
                                                <Link 
                                                    to={`/class-action/${ca.id}`}
                                                    className="view-btn"
                                                >
                                                    View Details
                                                </Link>
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            )}
                        </div>
                    )}

                    {activeTab === 'create' && (
                        <div className="create-section">
                            <Link to="/create-class-action" className="create-form-link">
                                <div className="create-card">
                                    <div className="create-icon">📝</div>
                                    <h2>Create New Class Action</h2>
                                    <p>Start a class action lawsuit and invite others to join</p>
                                    <button className="start-btn">Get Started →</button>
                                </div>
                            </Link>
                        </div>
                    )}
                </div>
            </div>
        </div>
    )
}
