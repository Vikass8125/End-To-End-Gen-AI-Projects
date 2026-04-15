
# Autonomous Insurance Claims Processing Agent

## Approach

This notebook implements a **LangGraph-based agentic workflow** for autonomous processing of First Notice of Loss (FNOL) documents. The system follows a deterministic, stateful pipeline:

```
Ingest → Extract → Validate → Route → Output
```

### Key Design Decisions

1. **LLM Used Only for Extraction & Reasoning**: Google Gemini extracts fields from unstructured text and generates explanation text. All routing logic is deterministic Python (no LLM routing).

2. **Pydantic Structured Output**: Forces type-safe extraction (each field has a defined type). Handles missing/inconsistent data gracefully.

3. **Priority-Based Routing**: 4-level priority ensures fraud claims are escalated regardless of damage amount.

4. **State Machine Pattern**: LangGraph's TypedDict state flows through nodes, allowing clear error handling and visibility.

5. **ACORD 2 Standard**: Documents follow industry-standard Automobile Loss Notice format (2016/10 edition).

---

## How to Run

### 1. Prerequisites
- Python 3.10+
- Google Gemini API key

### 2. Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Add your Gemini API key
echo "GEMINI_API_KEY=your-key-here" > .env
```

### 3. Run the Notebook

```bash
jupyter notebook agent.ipynb
# Or in VS Code: Open agent.ipynb and Run All Cells
```

### 4. Output
- **Processing logs**: Show at each node (ingest, extract, validate, route, output)
- **JSON results**: Saved to `outputs/` folder
- **Summary table**: Shows routing decisions and statistics
- **Graph visualization**: Mermaid diagram of the pipeline

---

## Architecture

### 1. **Ingest Node**
- Reads TXT or PDF files from `test-docs/` folder
- Extracts raw text (PDF: uses pypdf library)
- Handles missing files gracefully

### 2. **Extract Node**
- Uses Google Gemini with Pydantic structured output
- Extracts 35+ FNOL fields
- Prevents hallucination via detailed system prompt
- Converts to dict for state storage

### 3. **Validate Node**
- Checks 11 mandatory fields (policy, dates, location, etc.)
- Runs consistency checks:
  - Police contacted but no report #?
  - Injury claim but no injury details?
  - Negative or zero damage amount?
- Populates `missing_fields` list

### 4. **Route Node**
- Applies 4 priority rules (in order):
  1. **Investigation Flag**: Fraud keywords (fraud, staged, inconsistent, etc.)
  2. **Specialist Queue**: Injury claims OR injured parties present
  3. **Manual Review**: ANY mandatory field missing
  4. **Fast-track**: Clean document, damage < \$25,000

- Uses LLM to generate professional reasoning text
- Handles multi-match scenarios (notes all applicable rules)

### 5. **Output Node**
- Builds final JSON:
  ```json
  {
    "file_name": "...",
    "extractedFields": {...},
    "missingFields": [...],
    "recommendedRoute": "...",
    "reasoning": "..."
  }
  ```
- Saves to `outputs/{filename}.json`
- Displays JSON in notebook

---

## Routing Rules (Priority Order)

### PRIORITY 1: Investigation Flag ⚠️
**Trigger**: Description contains fraud keywords:
- fraud, fraudulent, inconsistent, staged, fabricated, suspicious, false, misleading

**Action**: Escalate to fraud investigation team immediately

**Example**:
```
Description: "Vehicle stolen but witness accounts inconsistent. Vehicle seen parked next morning. Incident appears staged."
→ Route: Investigation Flag
```

---

### PRIORITY 2: Specialist Queue 🏥
**Trigger**: 
- Claim type contains "injury", OR
- `injured_parties` field is not empty

**Action**: Route to injury claims specialist (requires medical records review, coordination with healthcare providers)

**Example**:
```
Claim Type: Auto - Injury
Injured Parties: "Driver - whiplash; Passenger - broken arm"
→ Route: Specialist Queue
```

---

### PRIORITY 3: Manual Review 📋
**Trigger**: ANY mandatory field is missing:
- policy_number, policyholder_name, date_of_loss, time_of_loss,
- location_street, description, claimant_name, contact_phone,
- asset_id (VIN), estimated_damage, claim_type

**Action**: Send to manual reviewer for field completion

**Example**:
```
Missing: time_of_loss, location_city_state_zip, VIN, estimated_damage
→ Route: Manual Review
```

---

### PRIORITY 4: Fast-track ⚡
**Trigger**:
- ALL mandatory fields present
- Estimated damage < \$25,000
- NO fraud keywords
- NO injury claims

**Action**: Auto-approve and proceed to settlement (SLA: 24 hours)

**Example**:
```
All fields complete, Damage: \$4,200, No injuries, No fraud indicators
→ Route: Fast-track
```

---

## Pydantic Schema

### FNOLExtraction (35 fields)

```python
# Policy Information
policy_number, policyholder_name, effective_dates, carrier, naic_code

# Incident Information  
date_of_loss, time_of_loss, location_street, location_city_state_zip,
location_country, description, police_contacted, report_number

# Involved Parties
claimant_name, driver_name, driver_license_number, third_party_name,
third_party_vehicle, contact_phone, contact_email, injured_parties, witnesses

# Asset Details
asset_type, asset_id (VIN), plate_number, make, model, year, 
estimated_damage (float), attachments, initial_estimate

# Claim Metadata
claim_type
```

All fields are `Optional[str]` or `Optional[float]` to handle missing data.

---

## Sample FNOL Documents

### 1. **fnol_fast_track.txt**
- Scenario: Clean claim, all fields present, low damage
- Route: Fast-track
- Estimated Damage: \$4,200

### 2. **fnol_manual_review.txt**
- Scenario: Missing mandatory fields (time, location, VIN, estimate)
- Route: Manual Review

### 3. **fnol_investigation_flag.txt**
- Scenario: Fraud keywords (inconsistent, staged)
- Route: Investigation Flag
- Estimated Damage: \$38,000

### 4. **fnol_specialist_queue.txt**
- Scenario: Injury claim (T-bone collision, driver + passenger injured)
- Route: Specialist Queue
- Estimated Damage: \$22,500

### 5. **fnol_multi_rule.txt**
- Scenario: Multiple rules match (fraud keywords + injury + missing fields)
- Route: Investigation Flag (highest priority)
- Note: Lists all matching rules in reasoning

---

## Edge Cases Handled

1. **File not found** → Error logged in state, skip to END
2. **Empty PDF** (scanned image) → Detect and prompt for OCR
3. **Whitespace-only fields** → Treated as None during validation
4. **Damage as string** ("\$4,200") → Parse and convert to float
5. **Damage ≤ 0** → Flagged as invalid
6. **Damage exactly \$25,000** → NOT fast-track (rule is strictly <)
7. **Police contacted but no report #** → Added to missing_fields
8. **Injury claim but no injury details** → Added to missing_fields
9. **Multiple fraud keywords** → List ALL in reasoning
10. **LLM extraction failure** → Catch exception, set all fields to None
11. **Case insensitivity** → All keyword matching is case-insensitive
12. **Multi-match routing** → Apply highest priority, note others in reasoning

---

## Tech Stack

| Component | Library | Version |
|-----------|---------|---------|
| Agentic Framework | LangGraph | Latest |
| LLM Integration | LangChain + LangChain-Google-GenAI | Latest |
| Language Model | Google Gemini 2.5 Flash | Latest |
| Type Safety | Pydantic | v2 |
| PDF Processing | PyPDF | Latest |
| Data Processing | Pandas | Latest |
| Configuration | python-dotenv | Latest |
| Visualization | IPython.display | Built-in |
| Table Formatting | tabulate | Latest |

---

## Results Output

### File Structure
```
test-docs/
  ├── fnol_fast_track.txt
  ├── fnol_manual_review.txt
  ├── fnol_investigation_flag.txt
  ├── fnol_specialist_queue.txt
  └── fnol_multi_rule.txt

outputs/
  ├── fnol_fast_track.json
  ├── fnol_manual_review.json
  ├── fnol_investigation_flag.json
  ├── fnol_specialist_queue.json
  └── fnol_multi_rule.json
```

### JSON Output Format
```json
{
  "file_name": "fnol_fast_track.txt",
  "extractedFields": {
    "policy_number": "POL-2024-88421",
    "policyholder_name": "James R. Mitchell",
    "estimated_damage": 4200.0,
    ...
  },
  "missingFields": [],
  "recommendedRoute": "Fast-track",
  "reasoning": "All mandatory fields complete. Estimated damage $4,200 is below $25,000 threshold. No fraud indicators detected."
}
```

---

## Performance Notes

- **Average processing time per claim**: ~8-12 seconds (limited by LLM API latency)
- **Throughput**: ~300-400 claims/hour on a 3-second average
- **Accuracy**: LLM extraction depends on document quality and clarity

---

## Limitations & Future Improvements

### Current Limitations
1. **PDF text extraction**: Only works on PDFs with text layer (not scanned images)
2. **OCR**: Not implemented (would need Tesseract or AWS Textract)
3. **Multi-language**: Currently English-only
4. **Handwritten forms**: Not supported (requires OCR + handwriting recognition)


