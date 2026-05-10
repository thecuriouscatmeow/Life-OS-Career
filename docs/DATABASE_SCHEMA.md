# Database Schema Reference

**Authority:** `db/schema.sql` (canonical) + `src/schema_reference.py` (validation map)

Always check schema BEFORE writing insert code. Use `src/db_utils.insert_row()` for safe inserts with automatic validation.

---

## Companies Table

Stores researched target companies.

| Column | Type | Required | Notes |
|--------|------|----------|-------|
| `id` | TEXT | ✅ | UUID, PRIMARY KEY |
| `notion_page_id` | TEXT | ❌ | Unique reference to Notion CRM record |
| `name` | TEXT | ✅ | Company name, UNIQUE |
| `website` | TEXT | ❌ | Company domain (https://...) |
| `industry` | TEXT | ❌ | Primary industry (e.g., "Enterprise Software") |
| `size` | TEXT | ❌ | Employee count bracket (e.g., "10000+", "5000-10000") |
| `trust_score` | INTEGER | ❌ | 1-10 rating (research-based) |
| `culture_score` | INTEGER | ❌ | 1-10 rating |
| `financial_score` | INTEGER | ❌ | 1-10 rating |
| `growth_score` | INTEGER | ❌ | 1-10 rating |
| `product_summary` | TEXT | ❌ | JSON array or plain text summary |
| `tech_stack` | TEXT | ❌ | JSON array of technologies used |
| `clients` | TEXT | ❌ | JSON array of notable customers |
| `risks` | TEXT | ❌ | JSON array of risks/concerns |
| `opportunities` | TEXT | ❌ | JSON array of growth areas |
| `positioning_notes` | TEXT | ❌ | Free-form competitive notes |
| `last_researched` | TEXT | ❌ | ISO 8601 timestamp of last research |
| `created_at` | TEXT | ✅ | Defaults to now |
| `updated_at` | TEXT | ✅ | Defaults to now |

**Example Insert:**
```python
from src.db_utils import insert_row
import uuid
from datetime import datetime

insert_row("companies", {
    "id": str(uuid.uuid4()),
    "name": "Infor",
    "website": "https://www.infor.com",
    "industry": "Enterprise Software",
    "size": "10000+",
    "product_summary": '["ERP", "SCM", "HCM"]',
    "tech_stack": '["Go", "React", "AWS"]',
    "positioning_notes": "Global leader in industry-specific cloud ERP",
    "last_researched": datetime.now().isoformat(),
})
```

---

## Job Tracking Table

Stores imported job postings.

| Column | Type | Required | Notes |
|--------|------|----------|-------|
| `id` | TEXT | ✅ | UUID, PRIMARY KEY |
| `notion_page_id` | TEXT | ❌ | Unique reference to Notion Job Tracker |
| `company` | TEXT | ✅ | Company name |
| `title` | TEXT | ✅ | Job title |
| `location` | TEXT | ❌ | City, State/Country |
| `url` | TEXT | ✅ | Original job posting URL |
| `description` | TEXT | ❌ | Full job description |
| `requirements` | TEXT | ❌ | JSON array of required qualifications |
| `preferred_qualifications` | TEXT | ❌ | JSON array of nice-to-haves |
| `salary_min` | REAL | ❌ | Minimum salary (numeric only) |
| `salary_max` | REAL | ❌ | Maximum salary (numeric only) |
| `salary_currency` | TEXT | ❌ | Currency code (default: "USD") |
| `status` | TEXT | ✅ | One of: `bookmarked`, `preparing`, `applied`, `interviewing`, `offer`, `accepted`, `rejected`, `withdrawn` |
| `posted_date` | TEXT | ❌ | ISO 8601 date job was posted |
| `deadline` | TEXT | ❌ | ISO 8601 application deadline |
| `applied_date` | TEXT | ❌ | ISO 8601 date you applied |
| `resume_variant_id` | TEXT | ❌ | FK to resume_versions |
| `cover_letter_path` | TEXT | ❌ | Path to generated cover letter |
| `referral_contact_id` | TEXT | ❌ | FK to crm_contacts |
| `narrative_angle` | TEXT | ❌ | Your personal narrative for this role |
| `notes` | TEXT | ❌ | Free-form notes |
| `follow_up_dates` | TEXT | ❌ | JSON array of planned follow-up dates |
| `created_at` | TEXT | ✅ | Defaults to now |
| `updated_at` | TEXT | ✅ | Defaults to now |

**Note:** `archetype_id` and `narrative_id` added by v2 migration.

---

## Validation Before Insert

Always use `src/db_utils.insert_row()`:

```python
from src.db_utils import insert_row

try:
    insert_row("companies", company_data)
except ValueError as e:
    print(f"Insert failed: {e}")  # Lists invalid columns
```

This prevents column name mismatches from hitting the database.

---

## Checking Your Data

If you're unsure about column names:

```bash
# List all columns for a table
sqlite3 db/career.db ".schema companies"

# Or check the schema map in Python
from src.schema_reference import get_valid_columns
print(get_valid_columns("companies"))
```
