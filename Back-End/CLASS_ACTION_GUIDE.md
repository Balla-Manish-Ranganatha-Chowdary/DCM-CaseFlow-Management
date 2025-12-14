# Class Action Lawsuit Feature

## Overview
The Class Action feature allows multiple users to join together in a single lawsuit. This is useful for cases where many people are affected by the same issue (e.g., consumer rights, environmental issues, employment disputes).

## Features

### 🎯 Core Functionality
- **Create Class Actions** - Any user can start a class action lawsuit
- **Join Existing Cases** - Users can browse and join open class actions
- **Document Support** - Upload supporting documents when creating or joining
- **RAG Integration** - Automatic legal section extraction from PDFs
- **Member Management** - Track all members and their contributions
- **Open/Closed Status** - Control when to stop accepting new members

### 📋 What Makes It Different from Regular Cases?
- **Multiple Plaintiffs** - Many users join as co-plaintiffs
- **Shared Outcome** - All members benefit from the judgment
- **Public Visibility** - All users can see and join open class actions
- **Member Count** - Tracks how many people have joined
- **Creator Control** - Creator can close membership when ready

## API Endpoints

### Create Class Action
```http
POST /api/class-actions/create
Content-Type: multipart/form-data

Fields:
- title: string (required)
- description: string (required)
- sections: string (optional, comma-separated)
- complexity: string (optional: simple, moderate, complex, highly_complex)
- user_id: int (required)
- document: file (optional, PDF for auto-extraction)
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/class-actions/create \
  -F "title=Consumer Rights Violation" \
  -F "description=Multiple consumers affected by false advertising" \
  -F "user_id=1" \
  -F "document=@evidence.pdf"
```

### Get All Class Actions
```http
GET /api/class-actions/
Query Parameters:
- include_closed: boolean (default: false)
```

Returns all class actions. By default, only shows open cases that users can join.

**Example:**
```bash
# Get open class actions
curl http://localhost:8000/api/class-actions/

# Get all class actions including closed
curl http://localhost:8000/api/class-actions/?include_closed=true
```

### Get Class Action Details
```http
GET /api/class-actions/{class_action_id}
```

Returns detailed information including all members.

**Example:**
```bash
curl http://localhost:8000/api/class-actions/1
```

**Response:**
```json
{
  "id": 1,
  "case_number": "CA-20241210123456",
  "title": "Consumer Rights Violation",
  "description": "Multiple consumers affected...",
  "complexity": "complex",
  "status": "pending",
  "creator_id": 1,
  "member_count": 15,
  "is_open": true,
  "filed_at": "2024-12-10T10:00:00",
  "members": [
    {
      "id": 1,
      "user_id": 1,
      "document_filename": "evidence.pdf",
      "statement": "Class action creator",
      "joined_at": "2024-12-10T10:00:00"
    },
    {
      "id": 2,
      "user_id": 5,
      "document_filename": "my_proof.pdf",
      "statement": "I was also affected by this issue",
      "joined_at": "2024-12-10T11:30:00"
    }
  ]
}
```

### Join Class Action
```http
POST /api/class-actions/{class_action_id}/join
Content-Type: multipart/form-data

Fields:
- user_id: int (required)
- statement: string (optional, why you're joining)
- document: file (optional, supporting evidence)
```

**Example:**
```bash
curl -X POST http://localhost:8000/api/class-actions/1/join \
  -F "user_id=5" \
  -F "statement=I was also affected by this false advertising" \
  -F "document=@my_evidence.pdf"
```

### Get Class Action Members
```http
GET /api/class-actions/{class_action_id}/members
```

Returns list of all members who joined.

### Get User's Class Actions
```http
GET /api/class-actions/user/{user_id}/joined
```

Returns all class actions a user has created or joined.

**Example:**
```bash
curl http://localhost:8000/api/class-actions/user/1/joined
```

### Close Class Action
```http
POST /api/class-actions/{class_action_id}/close
Body: { "user_id": 1 }
```

Close the class action to new members. Only the creator can do this.

**Example:**
```bash
curl -X POST http://localhost:8000/api/class-actions/1/close \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1}'
```

### Leave Class Action
```http
DELETE /api/class-actions/{class_action_id}/leave
Body: { "user_id": 5 }
```

Leave a class action. Creator cannot leave their own class action.

**Example:**
```bash
curl -X DELETE http://localhost:8000/api/class-actions/1/leave \
  -H "Content-Type: application/json" \
  -d '{"user_id": 5}'
```

## Database Setup

### Run Setup Script
```bash
# Windows
setup_class_actions.bat

# Or manually
python -c "from app.database import engine; from app.models import Base; Base.metadata.create_all(bind=engine)"
```

### Database Schema

**class_actions table:**
- Stores class action lawsuit information
- Similar to regular cases but with member tracking
- `is_open` controls if new members can join
- `member_count` tracks total members

**class_action_members table:**
- Links users to class actions
- Stores each member's document and statement
- Prevents duplicate memberships (unique constraint)

## User Workflow

### Creating a Class Action

1. **User decides to start a class action**
   - Has evidence of widespread issue
   - Wants to join forces with others

2. **Fill out creation form**
   - Title: "Consumer Rights Violation"
   - Description: Detailed explanation
   - Upload supporting document (optional)

3. **System processes**
   - Creates class action case
   - Automatically adds creator as first member
   - Generates unique case number (CA-YYYYMMDDHHMMSS)
   - If PDF uploaded, extracts legal sections

4. **Class action is now visible to all users**

### Joining a Class Action

1. **User browses available class actions**
   - Sees list of open cases
   - Reads descriptions and member counts

2. **User finds relevant case**
   - Reviews case details
   - Sees how many members already joined

3. **User joins**
   - Provides statement explaining their situation
   - Uploads supporting document (optional)

4. **User is now a member**
   - Member count increases
   - User appears in member list

### Managing Class Action

**Creator can:**
- Close membership when enough people joined
- Cannot leave their own class action
- Case proceeds like regular case once closed

**Members can:**
- Leave before case is scheduled
- View all other members
- Upload additional documents

**Judges:**
- See total member count
- Access all member documents
- Handle like complex case with multiple plaintiffs

## Frontend Integration

### Display All Class Actions
```javascript
const fetchClassActions = async () => {
  const response = await fetch('/api/class-actions/');
  const classActions = await response.json();
  
  return classActions.map(ca => ({
    id: ca.id,
    caseNumber: ca.case_number,
    title: ca.title,
    description: ca.description,
    memberCount: ca.member_count,
    isOpen: ca.is_open,
    filedAt: ca.filed_at
  }));
};
```

### Join Class Action
```javascript
const joinClassAction = async (classActionId, userId, statement, document) => {
  const formData = new FormData();
  formData.append('user_id', userId);
  if (statement) formData.append('statement', statement);
  if (document) formData.append('document', document);
  
  const response = await fetch(`/api/class-actions/${classActionId}/join`, {
    method: 'POST',
    body: formData
  });
  
  return await response.json();
};
```

### Create Class Action
```javascript
const createClassAction = async (title, description, userId, document) => {
  const formData = new FormData();
  formData.append('title', title);
  formData.append('description', description);
  formData.append('user_id', userId);
  if (document) formData.append('document', document);
  
  const response = await fetch('/api/class-actions/create', {
    method: 'POST',
    body: formData
  });
  
  return await response.json();
};
```

## Example Use Cases

### 1. Consumer Protection
```
Title: "False Advertising by XYZ Company"
Description: "Company advertised product with features that don't exist"
Members: 50+ consumers who purchased the product
Outcome: Refunds or compensation for all members
```

### 2. Employment Dispute
```
Title: "Unpaid Overtime Wages"
Description: "Employer failed to pay overtime to multiple employees"
Members: 20+ current and former employees
Outcome: Back pay for all affected employees
```

### 3. Environmental Issue
```
Title: "Water Contamination in Neighborhood"
Description: "Factory polluted local water supply"
Members: 100+ residents affected
Outcome: Cleanup and compensation
```

### 4. Data Breach
```
Title: "Personal Data Leak"
Description: "Company failed to protect customer data"
Members: 1000+ affected customers
Outcome: Compensation and improved security
```

## Best Practices

### For Creators
- Write clear, detailed descriptions
- Upload strong supporting evidence
- Close membership when you have enough people
- Keep members informed of progress

### For Members
- Only join if genuinely affected
- Provide honest statement
- Upload relevant evidence
- Stay engaged with case updates

### For Judges
- Review all member documents
- Consider collective impact
- Ensure fair representation
- Handle with appropriate complexity

## Security & Validation

### Prevents:
- ✅ Duplicate memberships (same user can't join twice)
- ✅ Joining closed class actions
- ✅ Creator leaving their own case
- ✅ Non-members leaving cases

### Validates:
- ✅ User exists before creating/joining
- ✅ Class action exists before joining
- ✅ Only creator can close membership
- ✅ File uploads are properly stored

## Testing

### Test Creating Class Action
```bash
curl -X POST http://localhost:8000/api/class-actions/create \
  -F "title=Test Class Action" \
  -F "description=This is a test case" \
  -F "user_id=1"
```

### Test Joining
```bash
curl -X POST http://localhost:8000/api/class-actions/1/join \
  -F "user_id=2" \
  -F "statement=I want to join this case"
```

### Test Viewing
```bash
# View all
curl http://localhost:8000/api/class-actions/

# View details
curl http://localhost:8000/api/class-actions/1

# View members
curl http://localhost:8000/api/class-actions/1/members
```

## Troubleshooting

### "Class action not found"
- Check if class action ID exists
- Verify database connection

### "You have already joined"
- User is already a member
- Check membership status first

### "Class action is no longer accepting members"
- Creator closed membership
- Case may be in progress

### "Only the creator can close"
- Only creator has permission
- Verify user_id matches creator_id

## Future Enhancements

- [ ] Member voting on settlement offers
- [ ] Discussion forum for members
- [ ] Email notifications to all members
- [ ] Member contribution tracking
- [ ] Settlement distribution calculator
- [ ] Member verification system
- [ ] Class action templates
- [ ] Automatic member matching
