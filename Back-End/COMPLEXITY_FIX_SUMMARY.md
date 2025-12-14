# Case Complexity Fix - Complete Solution

## The Problem

The application has TWO different ways to file cases:

1. **New Method (UserFileCasePage.jsx)**: User enters legal sections, backend calculates complexity
2. **Old Method (UserPage.jsx)**: User manually selects complexity from dropdown

The backend was only handling the new method, causing errors when using the old method.

## The Solution

Updated the backend to support BOTH methods:

### 1. Main Endpoint: `/api/cases/file` (FormData)

**Now accepts:**
- `title` (required)
- `description` (required)
- `sections` (optional) - for auto-calculation
- `complexity` (optional) - for manual selection
- `user_id` (required)
- `document` (optional)

**Logic:**
```python
if complexity:
    # Use manual complexity (old method)
    case_complexity = CaseComplexity(complexity)
else:
    # Calculate from sections (new method)
    case_complexity = calculate_complexity_from_sections(sections)
```

### 2. Legacy Endpoint: `/api/cases/file-json` (JSON)

For the old UserPage.jsx that sends JSON with query parameter.

**Accepts:**
- JSON body with `title`, `description`, `complexity`
- Query parameter: `user_id`

## How It Works Now

### Scenario 1: New Frontend (UserFileCasePage)
```javascript
// Sends FormData with sections
formData.append('sections', 'Section 420, Section 120B')
// Backend calculates: 2 sections = SIMPLE
```

### Scenario 2: Old Frontend (UserPage)
```javascript
// Sends JSON with manual complexity
{ 
  title: "...",
  description: "...",
  complexity: "simple"  // User selected
}
// Backend uses: CaseComplexity("simple") = SIMPLE
```

## Complexity Calculation Rules

When sections are provided:
- **1-2 sections** → Simple (30 min)
- **3-4 sections** → Moderate (60 min)
- **5-7 sections** → Complex (120 min)
- **8+ sections** → Highly Complex (180 min)

## Testing

### Test New Method (with sections):
```bash
curl -X POST "http://localhost:8000/api/cases/file" \
  -F "title=Test Case" \
  -F "description=Test Description" \
  -F "sections=Section 420, Section 120B" \
  -F "user_id=1"
```

### Test Old Method (with complexity):
```bash
curl -X POST "http://localhost:8000/api/cases/file" \
  -F "title=Test Case" \
  -F "description=Test Description" \
  -F "complexity=simple" \
  -F "user_id=1"
```

### Test Legacy JSON Endpoint:
```bash
curl -X POST "http://localhost:8000/api/cases/file-json?user_id=1" \
  -H "Content-Type: application/json" \
  -d '{"title":"Test","description":"Test","complexity":"simple"}'
```

## Changes Made

**File: `Back-End/app/routers/cases.py`**

1. ✅ Made `sections` parameter optional with default empty string
2. ✅ Added optional `complexity` parameter
3. ✅ Added logic to handle both manual and auto-calculated complexity
4. ✅ Added `/file-json` endpoint for legacy support
5. ✅ Added debug logging to track which method is used
6. ✅ Proper enum conversion for both scenarios

## Verification

After the changes, you should see in the server logs:

**For new method:**
```
DEBUG: Calculated complexity from sections: CaseComplexity.SIMPLE
DEBUG: Final complexity: CaseComplexity.SIMPLE, type: <enum 'CaseComplexity'>, value: simple
```

**For old method:**
```
DEBUG: Using manual complexity: CaseComplexity.SIMPLE
DEBUG: Final complexity: CaseComplexity.SIMPLE, type: <enum 'CaseComplexity'>, value: simple
```

## Result

✅ Both old and new frontends now work correctly
✅ No more enum errors
✅ Backward compatible with existing code
✅ Server auto-reloaded with changes

## Try It Now!

1. **New Frontend**: Go to "File New Case" page, enter sections
2. **Old Frontend**: Use UserPage with complexity dropdown
3. Both should work without errors! 🎉
