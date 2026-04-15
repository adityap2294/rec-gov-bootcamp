# IES Tariff-as-Code — Demo Runbook

## How to Run, How to Input Data, How to Scale

---

## 1. How to Run the Engine (Step-by-Step Commands)

### First Time Setup (one time only)

```bash
# Navigate to project
cd /Users/aditya/Renewalytics/Ies-bootcamp/project_demo

# Install optional dependency for schema validation
pip3 install jsonschema

# Run the full engine
python3 tariff_engine.py
```

### What Happens When You Run It

```
python3 tariff_engine.py
```

The engine runs 6 steps automatically:

| Step | What happens | Output |
|---|---|---|
| Step 1 | Reads tariff data → produces IES Policy Pack JSON | Prints pack ID, name, hash |
| Step 2 | Validates policy pack against official IES schema | Prints VALID or INVALID |
| Step 3 | Loads policy pack + sample meter data → computes bill | Prints full bill breakdown |
| Step 4 | Runs 6 test vectors to prove determinism | Prints PASS/FAIL for each |
| Step 5 | Saves all output files to disk | 4 JSON files saved |
| Step 6 | Shows DeDi publishing info (ready for dev kit) | Prints what to register |

### Output Files Created

After running, you'll find these in the `project_demo/` folder:

```
project_demo/
├── tariff_engine.py                  ← The engine (you run this)
├── output_delhi_policy_pack.json     ← Delhi tariff as IES_Program JSON
├── output_bescom_policy_pack.json    ← BESCOM tariff as IES_Program JSON
├── output_bill.json                  ← Computed bill with full breakdown
└── output_sample_meter_data.json     ← The meter data that was used as input
```

### Quick Verification Commands

```bash
# View the generated policy pack
cat output_delhi_policy_pack.json | python3 -m json.tool

# View the computed bill
cat output_bill.json | python3 -m json.tool

# Verify SHA-256 hash of policy pack (proves tamper-proof)
python3 -c "
import json, hashlib
with open('output_delhi_policy_pack.json') as f:
    data = json.load(f)
h = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',',':')).encode()).hexdigest()
print(f'SHA-256: {h}')
"

# Run just the test vectors (quick check)
python3 -c "from tariff_engine import run_test_vectors; run_test_vectors()"
```

---

## 2. How Shubham Gives You Data

### The Process

```
Shubham (Domain Expert)              Aditya (Developer)
─────────────────────                ─────────────────
                                     
1. Gets tariff order PDF             
   from SERC website                 
                                     
2. Reads it, fills the               
   template below                    
         │                           
         │ (shares on WhatsApp,      
         │  email, or Google Sheet)   
         ▼                           
                                     3. Copies the data into
                                        tariff_engine.py as a
                                        new Python dict
                                     
                                     4. Runs: python3 tariff_engine.py
                                     
                                     5. Engine produces policy pack,
                                        validates, computes bill,
                                        runs tests
```

### The Template Shubham Fills

Shubham doesn't need to know Python. He just fills this table for each state/category:

```
STATE:              _______________
AUTHORITY (SERC):   _______________
CONSUMER CATEGORY:  _______________
EFFECTIVE FROM:     _______________
TARIFF TYPE:        TELESCOPIC / NON-TELESCOPIC

SLABS:
  Slab 1:  From ___ to ___ units  →  Rs ___/kWh
  Slab 2:  From ___ to ___ units  →  Rs ___/kWh
  Slab 3:  From ___ to ___ units  →  Rs ___/kWh
  Slab 4:  From ___ to ___ units  →  Rs ___/kWh
  Slab 5:  Above ___ units        →  Rs ___/kWh

TIME-OF-USE (Yes/No): ___
  If Yes:
    Morning Peak:  ___ AM to ___ AM  →  +___% surcharge
    Evening Peak:  ___ PM to ___ PM  →  +___% surcharge
    Off-Peak Night: ___ PM to ___ AM →  -___% discount

FIXED CHARGE:           Rs ___/kW/month
SANCTIONED LOAD:        ___ kW
ELECTRICITY DUTY:       ___% 
OTHER SURCHARGES:       ___% (name: _______________)

TARIFF ORDER PDF LINK:  _______________
```

### Example: Shubham Fills for Maharashtra (MERC)

```
STATE:              Maharashtra
AUTHORITY (SERC):   MERC
CONSUMER CATEGORY:  LT Residential
EFFECTIVE FROM:     2024-04-01
TARIFF TYPE:        TELESCOPIC

SLABS:
  Slab 1:  From 0 to 100 units      →  Rs 4.25/kWh
  Slab 2:  From 101 to 300 units     →  Rs 7.50/kWh
  Slab 3:  From 301 to 500 units     →  Rs 10.50/kWh
  Slab 4:  Above 500 units           →  Rs 12.00/kWh

TIME-OF-USE: No

FIXED CHARGE:           Rs 30/kW/month
SANCTIONED LOAD:        3 kW
ELECTRICITY DUTY:       10%
OTHER SURCHARGES:       0%

TARIFF ORDER PDF LINK:  https://merc.gov.in/...
```

### How Aditya Adds It to the Engine

Aditya takes Shubham's table and adds this dict to `tariff_engine.py`:

```python
MAHARASHTRA_RESIDENTIAL_TARIFF = {
    "state": "Maharashtra",
    "authority": "MERC",
    "category": "LT Residential",
    "effective_from": "2024-04-01",
    "tariff_type": "TELESCOPIC",
    "slabs": [
        {"min": 0,   "max": 100,  "rate": 4.25},
        {"min": 101, "max": 300,  "rate": 7.50},
        {"min": 301, "max": 500,  "rate": 10.50},
        {"min": 501, "max": None, "rate": 12.00},
    ],
    "tou_enabled": False,
    "tou_slots": [],
    "fixed_charge_per_kw_month": 30.00,
    "sanctioned_load_kw": 3.0,
    "electricity_duty_percent": 10.0,
    "pension_surcharge_percent": 0.0,
}
```

Then in `main()`, add two lines:

```python
mh_pack = parse_tariff_to_policy_pack(MAHARASHTRA_RESIDENTIAL_TARIFF)
bill = calculate_bill(mh_pack, SAMPLE_METER_DATA, {...})
```

Run again. Done. New state added in 5 minutes.

---

## 3. Demo Script (What You Say and Do on Day 3)

### Slide 1: The Problem (30 seconds)

**Say:** "India has thousands of tariff configurations across states. Each exists as a PDF. Every billing vendor independently codes the logic. Two systems compute different bills for the same usage. There's no standard audit trail."

### Live Demo Step 1: Show the Tariff Data (30 seconds)

```bash
# Show what Shubham extracted from the Delhi tariff order
python3 -c "
from tariff_engine import DELHI_DOMESTIC_TARIFF
import json
print(json.dumps(DELHI_DOMESTIC_TARIFF, indent=2))
"
```

**Say:** "Our domain expert reads the DERC tariff order and extracts this structured data. 5 slabs, 3 ToU slots, fixed charges, duties."

### Live Demo Step 2: Generate the Policy Pack (30 seconds)

```bash
python3 -c "
from tariff_engine import parse_tariff_to_policy_pack, DELHI_DOMESTIC_TARIFF, compute_hash
import json
pack = parse_tariff_to_policy_pack(DELHI_DOMESTIC_TARIFF)
print(json.dumps(pack, indent=2))
print(f'\nSHA-256 hash: {compute_hash(pack)}')
"
```

**Say:** "Our parser converts this into an IES-compliant Policy Pack — valid against the IES_Program schema, with a SHA-256 content hash. This JSON IS the tariff. Any billing system can load it."

### Live Demo Step 3: Compute a Bill (30 seconds)

```bash
python3 -c "
from tariff_engine import *
import json
pack = parse_tariff_to_policy_pack(DELHI_DOMESTIC_TARIFF)
extras = {
    'fixed_charge_per_kw_month': 25.0,
    'sanctioned_load_kw': 3.0,
    'electricity_duty_percent': 5.0,
    'pension_surcharge_percent': 5.0,
}
bill = calculate_bill(pack, SAMPLE_METER_DATA, extras)
s = bill['billing_summary']
print(f'Consumption: {s[\"total_consumption_kwh\"]} kWh')
print(f'Energy charge: Rs {s[\"base_energy_charge\"]}')
print(f'ToU adjustment: Rs {s[\"tou_adjustment\"]}')
print(f'Total bill: Rs {s[\"total_bill\"]}')
print(f'Bill hash: {bill[\"determinism_proof\"][\"bill_hash\"]}')
"
```

**Say:** "Same policy pack, same meter data, same bill. Every time. The bill hash proves it. Any other system loading this policy pack will produce the identical result."

### Live Demo Step 4: Run Test Vectors (30 seconds)

```bash
python3 -c "from tariff_engine import run_test_vectors; run_test_vectors()"
```

**Say:** "6 test vectors — slab-only, ToU surcharge, ToU discount, zero consumption, missing data handling. All pass. All deterministic."

### Live Demo Step 5: Show Multi-State (30 seconds)

```bash
python3 -c "
from tariff_engine import *
import json

# Two states, same engine
delhi = parse_tariff_to_policy_pack(DELHI_DOMESTIC_TARIFF)
bescom = parse_tariff_to_policy_pack(BESCOM_DOMESTIC_TARIFF)

print(f'Delhi:  {delhi[\"programName\"]}  |  Hash: {compute_hash(delhi)[:16]}...')
print(f'BESCOM: {bescom[\"programName\"]}  |  Hash: {compute_hash(bescom)[:16]}...')
print()
print('Same engine, different policy packs. Any state, any tariff structure.')
"
```

**Say:** "One engine, many states. Delhi has ToU, BESCOM doesn't. Both produce valid IES policy packs. Adding a new state takes 5 minutes — our domain expert fills a template, we add it."

### Live Demo Step 6: Schema Validation (15 seconds)

```bash
python3 -c "
from tariff_engine import *
pack = parse_tariff_to_policy_pack(DELHI_DOMESTIC_TARIFF)
valid, msg = validate_against_schema(pack, '../ies-docs-main/implementation-guides/data_exchange/openapi/extracted/IES_Program.schema.json')
print(f'IES Schema Validation: {msg}')
"
```

**Say:** "Validated against the official IES_Program schema. Spec-compliant."

### Closing (15 seconds)

**Say:** "To summarize — tariff order PDF goes in, IES-compliant policy pack comes out, deterministic billing engine proves conformance. Published to DeDi with content hash for anyone to discover and use. Adding new states is a 5-minute data entry task, not a coding task."

---

## 4. Multi-State Scale — How It Works Across India

### Current State

```
┌──────────────────────────────────────────────────────────────┐
│                    OUR ENGINE TODAY                            │
│                                                                │
│   Delhi (DERC)     ──→  Policy Pack  ──→  ✓ Schema Valid      │
│   Karnataka (KERC) ──→  Policy Pack  ──→  ✓ Schema Valid      │
│                                                                │
│   Same engine. Same schema. Different tariff data.             │
└──────────────────────────────────────────────────────────────┘
```

### How It Scales to All India

India has 28 states + 8 UTs. Each has:
- 1 SERC (State Electricity Regulatory Commission)
- 1-5 DISCOMs per state
- 3-8 consumer categories per DISCOM (residential, commercial, industrial, agricultural, etc.)

That's roughly **500-800 unique tariff configurations** across India.

### The Scale Model

```
                    ┌─────────────────────────┐
                    │     SERC Tariff Orders   │
                    │  (28 states + 8 UTs)     │
                    └────────────┬────────────┘
                                 │
                    ┌────────────▼────────────┐
                    │   Domain Expert Team     │
                    │   (Shubham + others)     │
                    │                          │
                    │   Reads PDFs             │
                    │   Fills templates        │
                    │   One per tariff config  │
                    └────────────┬────────────┘
                                 │
              ┌──────────────────▼──────────────────┐
              │         TARIFF DATA REGISTRY         │
              │                                      │
              │  delhi_domestic.json                  │
              │  delhi_commercial.json                │
              │  karnataka_lt2a.json                  │
              │  karnataka_lt3_commercial.json        │
              │  maharashtra_residential.json         │
              │  tamil_nadu_domestic.json             │
              │  ... (500-800 files)                  │
              │                                      │
              │  Each file = one tariff template      │
              │  Same format. Same fields.            │
              └──────────────────┬──────────────────┘
                                 │
              ┌──────────────────▼──────────────────┐
              │         OUR ENGINE (unchanged)        │
              │                                      │
              │  parse_tariff_to_policy_pack()        │
              │  calculate_bill()                     │
              │  validate_against_schema()            │
              │  compute_hash()                       │
              │                                      │
              │  ONE engine. ANY tariff.              │
              └──────────────────┬──────────────────┘
                                 │
              ┌──────────────────▼──────────────────┐
              │         IES POLICY PACK REGISTRY      │
              │         (Published to DeDi)           │
              │                                      │
              │  Each state's tariffs as IES_Program  │
              │  Discoverable by any billing system   │
              │  Verifiable via SHA-256 hash          │
              │  Executable by any conformant engine  │
              └──────────────────────────────────────┘
```

### What Adding a New State Looks Like

**Time required: 5-15 minutes per tariff configuration**

```
Step 1 (Shubham, 10 min):
    - Go to state SERC website
    - Download latest tariff order PDF
    - Fill the template (slabs, ToU, charges)

Step 2 (Aditya, 2 min):
    - Add the dict to tariff_engine.py (copy-paste + change numbers)
    - OR load from a JSON file (even simpler)

Step 3 (Automated, 1 sec):
    - Run engine
    - Policy pack generated
    - Schema validated
    - Hash computed
    - Published to DeDi
```

### Why This Scales

| Challenge | How we solve it |
|---|---|
| **500+ tariff configs** | Each is just a data file. Engine is the same. No new code per state. |
| **Tariff changes (1-2x per year)** | Domain expert updates the template. Re-run. New hash published. |
| **Cross-state comparison** | Load two policy packs → same schema → directly comparable |
| **Billing vendor onboarding** | Vendor loads policy pack from DeDi → runs their own engine → results must match our test vectors |
| **Audit trail** | Every policy pack has: content hash, creation date, issuer, schema version |
| **Multiple consumer categories** | Same engine. Different tariff data. "delhi_commercial", "delhi_industrial", etc. |

### Scale Numbers

```
Today (Bootcamp demo):
  2 states  ×  1 category each  =  2 policy packs

Phase 1 (Post-bootcamp):
  5 states  ×  3 categories     =  15 policy packs

Phase 2 (Production):
  28 states ×  5 categories avg =  140 policy packs

Full scale:
  36 (states+UTs) × multiple DISCOMs × multiple categories = 500-800 policy packs
  
  All using the SAME engine.
  All validated against the SAME schema.
  All producing DETERMINISTIC billing results.
```

---

## 5. How Meter Data Comes In

### At the Bootcamp

IES provides sample meter data. We use it as-is. It looks like this:

```json
{
  "objectType": "REPORT",
  "resources": [
    {
      "resourceName": "METER_001",
      "intervals": [
        {
          "id": 1,
          "intervalPeriod": {"start": "2026-04-01T08:00:00Z"},
          "payloads": [
            {"type": "USAGE", "values": [3.1]},
            {"type": "DATA_QUALITY", "values": ["VALID"]}
          ]
        }
      ]
    }
  ]
}
```

**Translation:** Meter METER_001 consumed 3.1 kWh at 8:00 AM. The reading is VALID.

### In Production (Future)

```
Smart Meter  →  AMISP System  →  IES_Report JSON  →  Our Billing Engine
                                  (standard format)

The meter data comes from the AMISP (meter company).
IES standardizes the format (IES_Report).
Our engine reads it regardless of which AMISP produced it.
That's the whole point of IES — one format, any source.
```

### How Our Engine Handles Data Quality

| Quality Flag | What our engine does |
|---|---|
| `VALID` | Uses the reading normally |
| `ESTIMATED` | Uses it but flags it in the bill output as estimated |
| `MISSING` | Excludes from billing, flags it as missing |
| `BAD` | Would exclude (not in current sample but easy to add) |

---

## 6. Quick Reference — All Commands

```bash
# Full engine run (all 6 steps)
python3 tariff_engine.py

# Just generate a policy pack
python3 -c "
from tariff_engine import *; import json
pack = parse_tariff_to_policy_pack(DELHI_DOMESTIC_TARIFF)
print(json.dumps(pack, indent=2))
"

# Just compute a bill
python3 -c "
from tariff_engine import *; import json
pack = parse_tariff_to_policy_pack(DELHI_DOMESTIC_TARIFF)
bill = calculate_bill(pack, SAMPLE_METER_DATA)
print(json.dumps(bill['billing_summary'], indent=2))
"

# Just run test vectors
python3 -c "from tariff_engine import run_test_vectors; run_test_vectors()"

# Validate schema
python3 -c "
from tariff_engine import *
pack = parse_tariff_to_policy_pack(DELHI_DOMESTIC_TARIFF)
print(validate_against_schema(pack, '../ies-docs-main/implementation-guides/data_exchange/openapi/extracted/IES_Program.schema.json'))
"

# Compare two states
python3 -c "
from tariff_engine import *
d = parse_tariff_to_policy_pack(DELHI_DOMESTIC_TARIFF)
b = parse_tariff_to_policy_pack(BESCOM_DOMESTIC_TARIFF)
print(f'Delhi:  {d[\"programName\"]}')
print(f'BESCOM: {b[\"programName\"]}')
"

# Get hash of any policy pack
python3 -c "
from tariff_engine import *
pack = parse_tariff_to_policy_pack(DELHI_DOMESTIC_TARIFF)
print(compute_hash(pack))
"

# View output files
cat output_delhi_policy_pack.json | python3 -m json.tool
cat output_bill.json | python3 -m json.tool
```

---

*Created for IES Bootcamp April 15-17, 2026 | Renewalytics Team*
