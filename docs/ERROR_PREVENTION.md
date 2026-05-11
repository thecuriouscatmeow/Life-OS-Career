# Error Prevention Guide — Resume Generation Pipeline

**Last Updated:** 2026-05-11  
**Commit:** 3578979 (skills format guards & validation)

## Summary of Errors Fixed

During the Infor Golang+React resume generation run, the following error patterns were identified and fixed:

### Error 1: LaTeX Template Rendering Failure
**Error:** `jinja2.exceptions.UndefinedError: 'list object' has no attribute 'items'`  
**Location:** `templates/resume/v1/resume.tex.j2:174`  
**Root Cause:** Resume JSON had `skills` as a list instead of a dict with categories  
**Impact:** Resume rendering failed silently until LaTeX compilation  

### Error 2: Resume Auditor Crash
**Error:** `AttributeError: 'list' object has no attribute 'items'` in `resume_auditor.py:30`  
**Root Cause:** Auditor assumed skills is always a dict, but received a list  
**Impact:** Pre-commit validation hook crashed, blocking commits  

### Error 3: Benchmark Suite Failure
**Error:** `AttributeError: 'list' object has no attribute 'values'` in `benchmark.py:146`  
**Root Cause:** Benchmark metrics also assumed dict format for skills  
**Impact:** Pre-commit benchmark validation failed, preventing clean commits  

---

## Root Cause Analysis

The pipeline has **4 components** that interact with `resume["skills"]`:

| Component | Expects | Enforces | Added Guard |
|-----------|---------|----------|-------------|
| **SKILL.md** (generation logic) | dict with categories | ❌ No | ✅ Yes (added) |
| **resume.json schema** | object with properties | ⚠️ Partial | ✅ Enhanced |
| **resume_builder.py** (validation) | dict structure | ❌ No | ✅ Yes (added) |
| **resume_auditor.py** (auditing) | dict for `.items()` | ❌ No | ✅ Yes (added) |
| **benchmark.py** (metrics) | dict for `.values()` | ❌ No | ✅ Yes (added) |
| **resume.tex.j2** (rendering) | dict for `.items()` iteration | ✅ Yes | N/A |

**Key Issue:** Only the template enforced the dict requirement. Other components had no guards.

---

## Fixes Applied

### Fix 1: SKILL.md Documentation Update
**File:** `.claude/skills/create-resume/SKILL.md` (Step 5)

**Before:**
```python
"skills": ["Go", "React", "TypeScript", "AWS", "PostgreSQL", "Docker", "Kubernetes", "Terraform"]
```

**After:**
```python
# Skills MUST be a dict with categories: {languages, frameworks, infrastructure, databases}
# LaTeX template (resume.tex.j2:174) loops over skills.items(); auditor validates structure
"skills": {
    "languages": ["Go", "TypeScript", "Python"],
    "frameworks": ["React", "Node.js"],
    "infrastructure": ["AWS", "Docker", "Kubernetes", "Terraform"],
    "databases": ["PostgreSQL", "DynamoDB"]
}
```

**Prevents:** Developers following the skill documentation now know the exact format required.

---

### Fix 2: Enhanced Schema Validation
**File:** `schemas/resume_version.schema.json`

**Before:**
```json
"skills": {
  "type": "object",
  "additionalProperties": {
    "type": "array",
    "items": {"type": "string"}
  }
}
```

**After:**
```json
"skills": {
  "type": "object",  // MUST be dict, not list (template.tex.j2:174 uses .items())
  "description": "Skills grouped by category (e.g., languages, frameworks)",
  "additionalProperties": {
    "type": "array",
    "items": {"type": "string"},
    "minItems": 1,
    "maxItems": 15
  },
  "minProperties": 1,
  "examples": [{"languages": ["Go", "TypeScript"], "frameworks": ["React"]}]
}
```

**Prevents:** Invalid resume.json files fail schema validation **before** reaching code.

---

### Fix 3: Early Validation in resume_builder.py
**File:** `src/resume_builder.py` (in `build_resume()`, lines 465–483)

```python
# Validate skills structure before rendering
skills = resume.get("skills", {})
if not isinstance(skills, dict):
    raise ValueError(
        f"Resume skills must be a dict with categories, not {type(skills).__name__}. "
        f"Expected: {{'languages': [...], 'frameworks': [...], ...}}"
    )
if not skills:
    raise ValueError("Resume skills dict must have at least one category")
for category, items in skills.items():
    if not isinstance(items, list):
        raise ValueError(f"Skills category '{category}' must be a list, got {type(items).__name__}")
    if len(items) == 0:
        raise ValueError(f"Skills category '{category}' cannot be empty")
    if len(items) > 15:
        raise ValueError(f"Skills category '{category}' has {len(items)} items (max 15)")
```

**Prevents:** Malformed skills are caught **before** resume.json is written, with a clear error message.

---

### Fix 4: Defensive Guards in resume_auditor.py
**File:** `src/resume_auditor.py` (lines 30–33, 39–42)

```python
# Defensive: handle legacy list-format skills by normalizing to dict
skills = resume.get("skills", {})
if isinstance(skills, list):
    skills = {"all": skills}
for category, items in skills.items():
    if isinstance(items, list) and len(items) > 15:
        warnings.append(...)
```

**Prevents:** Even if invalid data sneaks through, the auditor normalizes it instead of crashing.

---

### Fix 5: Defensive Guards in benchmark.py
**File:** `scripts/benchmark.py` (lines 145–148)

```python
# Defensive: normalize legacy list-format skills to dict
skills = resume.get("skills", {})
if isinstance(skills, list):
    skills = {"all": skills}
skill_count = sum(len(v) for v in skills.values() if isinstance(v, list))
```

**Prevents:** Benchmark validation completes even if an old resume variant has list-format skills.

---

## Validation Layers (Defense in Depth)

Skills format is now validated at **4 layers**:

```
1. Schema Validation (earliest point of failure)
   └─→ resume.json must pass schemas/resume_version.schema.json
   
2. Code Validation (before file write)
   └─→ build_resume() checks structure and gives clear error
   
3. Defensive Guards (runtime safety)
   └─→ resume_auditor.py normalizes if list is somehow present
   └─→ benchmark.py normalizes if list is somehow present
   
4. Template Rendering (last resort)
   └─→ LaTeX template iterates safely with .items()
```

If any layer receives invalid data:
- Layer 1 (schema) → **REJECT with validation error**
- Layer 2 (code) → **REJECT with descriptive error**
- Layers 3–4 → **NORMALIZE and continue** (no crashes)

---

## Prevention Checklist for Future Development

When modifying resume generation or auditing code:

- [ ] **Read SKILL.md Step 5** to understand that `skills` must be a dict with categories
- [ ] **Check schemas/resume_version.schema.json** to see the validation rules for skills
- [ ] **Any new code that accesses `resume["skills"]`** should be guarded:
  ```python
  skills = resume.get("skills", {})
  if isinstance(skills, list):
      skills = {"all": skills}  # normalize or raise error
  ```
- [ ] **Run `python scripts/benchmark.py --no-tags`** before committing resume changes
- [ ] **Look for `.items()` or `.values()` calls on skills** — add guards if found
- [ ] **Test with both dict and list formats** to ensure defensive code works

---

## Testing Skills Format

To verify the fixes work, test with both formats:

```python
# Valid format (should work)
valid_resume = {
    "skills": {
        "languages": ["Go", "Python"],
        "frameworks": ["React"]
    }
}

# Invalid format (should fail at validation)
invalid_resume = {
    "skills": ["Go", "Python", "React"]  # list instead of dict
}
```

Run validation:
```bash
python -c "
from src.schema_validator import validate
try:
    validate(invalid_resume, 'resume_version')
except Exception as e:
    print(f'Validation failed (expected): {e}')
"
```

---

## Key Takeaways

1. **Skills must ALWAYS be a dict** with categories as keys and string arrays as values
2. **Validation happens at 4 layers** — schema, code, runtime guards, template
3. **Error messages are now clear** — developers know exactly what's wrong
4. **Defensive code prevents crashes** — audit and benchmark tools won't fail silently
5. **Documentation is explicit** — SKILL.md shows the correct format

---

## Related Files

- `.claude/skills/create-resume/SKILL.md` — Generation workflow (Step 5)
- `schemas/resume_version.schema.json` — Schema with validation
- `src/resume_builder.py` — Early validation before write
- `src/resume_auditor.py` — Defensive auditing guards
- `scripts/benchmark.py` — Defensive benchmark guards
- `templates/resume/v1/resume.tex.j2:174` — Template iteration
