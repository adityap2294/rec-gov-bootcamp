# IES Bootcamp — Schemas & Roles Guide

## Table of Contents
1. [Schemas We Need — Exact Files & Paths](#1-schemas-we-need--exact-files--paths)
2. [Roles — What Shubham Does vs What Aditya Does](#2-roles--what-shubham-does-vs-what-aditya-does)

---

## 1. Schemas We Need — Exact Files & Paths

### MUST USE (directly in our code)

| # | File | Path | Why |
|---|---|---|---|
| 1 | **IES_Program schema** | `ies-docs-main/implementation-guides/data_exchange/openapi/extracted/IES_Program.schema.json` | Our **main output** — validate our policy pack against this |
| 2 | **IES_Attribute schema** | `ies-docs-main/implementation-guides/data_exchange/openapi/extracted/IES_Attribute.schema.json` | Defines slab definitions, ToU slots inside the program |
| 3 | **TOU_Adjustment schema** | `ies-docs-main/implementation-guides/data_exchange/openapi/extracted/TOU_Adjustment.schema.json` | Defines each time slot surcharge/discount object |
| 4 | **JSON-LD Context** | `ies-docs-main/implementation-guides/data_exchange/ies_context.jsonld` | We put `"@context"` pointing to this in every JSON we produce |
| 5 | **Tariff Example** | `ies-docs-main/implementation-guides/data_exchange/examples/tariff_specification_example.jsonld` | **Our template** — copy this structure, fill real tariff data |
| 6 | **IES_Report schema** | `ies-docs-main/implementation-guides/data_exchange/openapi/extracted/IES_Report.schema.json` | Validates meter data input to our billing engine |
| 7 | **Telemetry Example** | `ies-docs-main/implementation-guides/data_exchange/examples/telemetry_report_example.jsonld` | Sample meter data — input to billing engine |

### REFERENCE ONLY (read to understand, don't code against)

| File | Path | Why read it |
|---|---|---|
| OpenADR base spec | `ies-docs-main/implementation-guides/data_exchange/openapi/openadr3.yaml` | Understand what IES extends from |
| IES OpenAPI spec | `ies-docs-main/implementation-guides/data_exchange/openapi/ies_data_exchange.yaml` | See how schemas are defined together |
| Data exchange README | `ies-docs-main/implementation-guides/data_exchange/README.md` | Understand public vs private exchange |
| Billing Summary VC | `ies-specs-main/energy-credentials/examples/billing-summary-vc.json` | See what a proper bill looks like in IES format |

### NOT NEEDED for our use case

Everything else — P2P trading, DER visibility, DigiLocker integration, energy credentials examples (utility-customer, generation-profile, storage-profile), demand flexibility. Ignore these completely.

---

## 2. Roles — What Shubham Does vs What Aditya Does

### What "interprets tariff orders" means — Shubham's job

A tariff order is a **legal document** (PDF, 50-100 pages) issued by a SERC (like DERC for Delhi). It looks something like this in English:

> *"For LT Domestic consumers, energy charges shall be levied on a telescopic slab basis as follows: For first 200 units — Rs 4.50 per kWh, for next 200 units — Rs 6.50 per kWh, for consumption above 400 units — Rs 8.00 per kWh. A Time-of-Day surcharge of 20% shall apply during morning peak hours (0600-1000) and 25% during evening peak hours (1800-2200). An off-peak rebate of 10% shall apply between 2300-0500 hours."*

**Shubham reads this and extracts:**

```
Tariff type:       TELESCOPIC (slab-based)
Consumer category: LT Domestic (residential)

Slabs:
  0-200 units      → Rs 4.50/kWh
  201-400 units    → Rs 6.50/kWh
  401+ units       → Rs 8.00/kWh

ToU adjustments:
  06:00-10:00      → +20% surcharge
  18:00-22:00      → +25% surcharge
  23:00-05:00      → -10% discount

Fixed charges:     Rs 50/month (if mentioned)
Electricity duty:  5% (if mentioned)
```

That's it. Shubham turns **legal language into a structured table**. No coding needed.

---

### What Aditya does — exact steps

#### Step 1: Take Shubham's extracted data and produce this JSON

Following the template from `tariff_specification_example.jsonld`:

```json
{
  "@context": "../ies_context.jsonld",
  "objectType": "PROGRAM",
  "id": "prog-ies-tariff-delhi-res-001",
  "createdDateTime": "2026-04-15T10:00:00Z",
  "modificationDateTime": "2026-04-15T10:00:00Z",
  "programName": "Delhi_Residential_Telescopic_TOU",
  "attributes": [
    {
      "type": "TARIFF_STRUCTURE",
      "values": ["HYBRID_TOU_SLAB"]
    },
    {
      "type": "SLAB_DEFINITION",
      "values": ["0-200:4.50", "201-400:6.50", "401-plus:8.00"]
    },
    {
      "type": "TOU_CAPABILITIES",
      "values": ["TIME_OF_USE_ENABLED"]
    },
    {
      "type": "TOU_SLOT",
      "values": [
        { "timeSlot": "06:00:00-10:00:00", "slotType": "SURCHARGE", "value": 20 },
        { "timeSlot": "18:00:00-22:00:00", "slotType": "SURCHARGE", "value": 25 },
        { "timeSlot": "23:00:00-05:00:00", "slotType": "DISCOUNT", "value": 10 }
      ]
    }
  ],
  "payloadDescriptors": [
    {
      "objectType": "EVENT_PAYLOAD_DESCRIPTOR",
      "payloadType": "PRICE",
      "units": "KWH",
      "currency": "INR"
    }
  ]
}
```

---

#### Step 2: Validate this JSON against `IES_Program.schema.json`

Write a Python script that loads the schema and checks our JSON is valid.

---

#### Step 3: Build a billing engine

A Python function that takes:
- **Input 1:** The policy pack JSON above
- **Input 2:** Meter data JSON (IES_Report format — 15-minute interval readings with timestamps)

And computes:

```python
def calculate_bill(policy_pack, meter_data):
    # 1. Read slabs from policy_pack.attributes where type == "SLAB_DEFINITION"
    # 2. Read ToU slots from policy_pack.attributes where type == "TOU_SLOT"
    # 3. For each meter interval:
    #      - Get kWh consumed and timestamp
    #      - Find which ToU slot this timestamp falls in
    #      - Get base slab rate for cumulative consumption
    #      - Apply ToU adjustment (surcharge or discount)
    # 4. Sum everything up
    # 5. Return bill with line-item breakdown
    return bill
```

---

#### Step 4: Create test vectors

Hardcoded input/output pairs:

```python
test_vectors = [
    {"input": {"units": 150, "time": "09:00"}, "expected_bill": 810.00},   # 150 × 4.50 × 1.20
    {"input": {"units": 350, "time": "14:00"}, "expected_bill": 2200.00},  # normal hours, no ToU
    {"input": {"units": 0},                     "expected_bill": 0.00},
]
```

Run all test vectors. If all pass → our engine is deterministic and conformant.

---

#### Step 5: Wrap it in an API

```
POST /tariff/parse       → takes tariff text → returns policy pack JSON
POST /bill/calculate     → takes policy pack + meter data → returns bill
GET  /tariff/{id}        → returns published policy pack (for DeDi discovery)
GET  /tariff/{id}/hash   → returns SHA-256 hash
```

---

#### Step 6: Register in DeDi

IES team will guide the exact API calls on-site.

---

### Summary in one line

**Shubham reads the tariff PDF and gives Aditya a table of numbers. Aditya turns that table into valid IES JSON and builds a billing calculator that proves any system gets the same answer.**

---

*Created for IES Bootcamp April 15-17, 2026 | Renewalytics Team*
