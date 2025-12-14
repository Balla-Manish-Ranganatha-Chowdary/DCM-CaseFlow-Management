import { useState, useEffect } from 'react'
import { SharedNavbar } from '../components/SharedNavbar'
import { useNavigate } from 'react-router'
import './CreateClassActionPage.css'

export function CreateClassActionPage() {
    const navigate = useNavigate()
    const [username, setUsername] = useState('')
    const [userId, setUserId] = useState(null)
    const [formData, setFormData] = useState({
        title: '',
        description: '',
        sections: '',
        complexity: ''
    })
    const [document, setDocument] = useState(null)
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    useEffect(() => {
        const storedUsername = localStorage.getItem('username')
        const storedUserId = localStorage.getItem('userId')
        if (storedUsername) setUsername(storedUsername)
        if (storedUserId) setUserId(parseInt(storedUserId))
    }, [])

    const handleInputChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value
        })
    }

    const handleFileChange = (e) => {
        setDocument(e.target.files[0])
    }

    const handleSubmit = async (e) => {
        e.preventDefault()
        setError('')
        setLoading(true)

        try {
            const formDataToSend = new FormData()
            formDataToSend.append('title', formData.title)
            formDataToSend.append('description', formData.description)
            formDataToSend.append('user_id', userId)
            
            if (formData.sections) {
                formDataToSend.append('sections', formData.sections)
            }
            
            if (formData.complexity) {
                formDataToSend.append('complexity', formData.complexity)
            }
            
            if (document) {
                formDataToSend.append('document', document)
            }

            const response = await fetch('http://localhost:8000/api/class-actions/create', {
                method: 'POST',
                body: formDataToSend
            })

            if (response.ok) {
                const data = await response.json()
                alert(`Class action created successfully!\nCase Number: ${data.case_number}`)
                navigate('/class-actions')
            } else {
                const errorData = await response.json()
                setError(errorData.detail || 'Failed to create class action')
            }
        } catch (err) {
            setError('Network error. Please check if the backend is running.')
            console.error('Error:', err)
        } finally {
            setLoading(false)
        }
    }

    return (
        <div className="create-class-action-page">
            <SharedNavbar role="user" username={username} />
            
            <div className="form-container">
                <div className="form-header">
                    <h1>Create Class Action Lawsuit</h1>
                    <p>Start a case that others can join</p>
                </div>

                <form onSubmit={handleSubmit} className="class-action-form">
                    {error && (
                        <div className="error-message">
                            {error}
                        </div>
                    )}

                    <div className="form-group">
                        <label htmlFor="title">Case Title *</label>
                        <input
                            type="text"
                            id="title"
                            name="title"
                            value={formData.title}
                            onChange={handleInputChange}
                            placeholder="e.g., Consumer Rights Violation by XYZ Company"
                            required
                        />
                    </div>

                    <div className="form-group">
                        <label htmlFor="description">Description *</label>
                        <textarea
                            id="description"
                            name="description"
                            value={formData.description}
                            onChange={handleInputChange}
                            placeholder="Describe the issue in detail. What happened? Who is affected? What are you seeking?"
                            rows="6"
                            required
                        />
                        <small>Be specific and detailed. This will help others understand if they should join.</small>
                    </div>

                    <div className="form-group">
                        <label htmlFor="sections">Legal Sections (Optional)</label>
                        <input
                            type="text"
                            id="sections"
                            name="sections"
                            value={formData.sections}
                            onChange={handleInputChange}
                            placeholder="e.g., Section 420, Section 120B"
                        />
                        <small>Comma-separated list of relevant legal sections</small>
                    </div>

                    <div className="form-group">
                        <label htmlFor="complexity">Complexity (Optional)</label>
                        <select
                            id="complexity"
                            name="complexity"
                            value={formData.complexity}
                            onChange={handleInputChange}
                        >
                            <option value="">Auto-detect from sections</option>
                            <option value="simple">Simple</option>
                            <option value="moderate">Moderate</option>
                            <option value="complex">Complex</option>
                            <option value="highly_complex">Highly Complex</option>
                        </select>
                        <small>Leave blank to auto-calculate based on legal sections</small>
                    </div>

                    <div className="form-group">
                        <label htmlFor="document">Supporting Document (Optional)</label>
                        <input
                            type="file"
                            id="document"
                            onChange={handleFileChange}
                            accept=".pdf,.doc,.docx,.jpg,.jpeg,.png"
                        />
                        <small>Upload evidence or supporting documents (PDF recommended for auto-extraction)</small>
                    </div>

                    <div className="info-box">
                        <h3>What happens next?</h3>
                        <ul>
                            <li>Your class action will be visible to all users</li>
                            <li>Others can join by providing their own evidence</li>
                            <li>You'll be automatically added as the first member</li>
                            <li>You can close membership when ready to proceed</li>
                        </ul>
                    </div>

                    <div className="form-actions">
                        <button
                            type="button"
                            className="cancel-btn"
                            onClick={() => navigate('/class-actions')}
                            disabled={loading}
                        >
                            Cancel
                        </button>
                        <button
                            type="submit"
                            className="submit-btn"
                            disabled={loading}
                        >
                            {loading ? 'Creating...' : 'Create Class Action'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    )
}
