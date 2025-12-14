# Case Filing Error Fix

## Problem

When filing a case, you got this error:
```
Error filing case: 'simple' is not among the defined enum values. 
Enum name: casecomplexity. Possible values: SIMPLE, MODERATE, COMPLEX, HIGHLY_COMP..
```

## Root Cause

The `calculate_complexity_from_sections()` function was returning lowercase string values like `'simple'`, but SQLAlchemy's Enum column expects the actual enum member `CaseComplexity.SIMPLE`.

## What Was Fixed

**File: `Back-End/app/routers/cases.py`**

### Before (Incorrect):
```python
def calculate_complexity_from_sections(sections_str: str) -> str:
    if num_sections <= 2:
        return 'simple'  # ❌ Returns string
    elif num_sections <= 4:
        return 'moderate'  # ❌ Returns string
    # ...
```

### After (Correct):
```python
def calculate_complexity_from_sections(sections_str: str) -> CaseComplexity:
    if num_sections <= 2:
        return CaseComplexity.SIMPLE  # ✅ Returns enum
    elif num_sections <= 4:
        return CaseComplexity.MODERATE  # ✅ Returns enum
    # ...
```

Also added the import:
```python
from app.models import Case, User, CaseStatus, CaseComplexity
```

## How It Works Now

1. User files a case with legal sections (e.g., "Section 420, Section 120B")
2. `calculate_complexity_from_sections()` counts the sections
3. Returns proper `CaseComplexity` enum member based on count:
   - 1-2 sections → `CaseComplexity.SIMPLE`
   - 3-4 sections → `CaseComplexity.MODERATE`
   - 5-7 sections → `CaseComplexity.COMPLEX`
   - 8+ sections → `CaseComplexity.HIGHLY_COMPLEX`
4. Database accepts the enum value without errors

## Testing

The fix has been applied and tested. You can now:

1. **Restart your backend** (if it's running):
   ```bash
   # Stop the current server (Ctrl+C)
   # Then restart:
   uvicorn main:app --reload
   ```

2. **Try filing a case** with any number of sections - it should work now!

## Verification

Run the test script to verify:
```bash
python test_case_filing.py
```

You should see all green checkmarks ✅

## No Database Changes Needed

This was purely a code fix - no database migration or schema changes required. The database enum was already correct; we just needed to send it the right type of value.
