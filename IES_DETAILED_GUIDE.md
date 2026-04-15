# IES Bootcamp — Detailed Technical Guide for Aditya & Shubham

## Table of Contents
1. [What is IES in Simple Terms](#1-what-is-ies-in-simple-terms)
2. [The Problem IES Solves](#2-the-problem-ies-solves)
3. [The 3 Use Cases Explained Simply](#3-the-3-use-cases-explained-simply)
4. [Our Choice: Machine Readable Policies (Tariff as Code)](#4-our-choice-machine-readable-policies-tariff-as-code)
5. [Understanding the IES Infrastructure They Provide](#5-understanding-the-ies-infrastructure-they-provide)
6. [Every File in the Repo — Explained](#6-every-file-in-the-repo--explained)
7. [Schema Deep Dive — What Each Schema Means](#7-schema-deep-dive--what-each-schema-means)
8. [End-to-End Flow — What We Build](#8-end-to-end-flow--what-we-build)
9. [Day-by-Day Execution Plan](#9-day-by-day-execution-plan)
10. [Scalability & Architecture Talking Points](#10-scalability--architecture-talking-points)

---

## 1. What is IES in Simple Terms

**Think of IES as "UPI for energy data."**

Just like UPI didn't build a bank — it created a common language so any bank can talk to any other bank — IES doesn't build a power system. It creates a **common language** so that:

- A DISCOM in Delhi can share data with the Karnataka regulator
- A billing app can read a tariff from any state and compute bills correctly
- A consumer can carry their electricity data (like a digital passport) and share it with anyone they choose
- A smart meter company can send data to any DISCOM in the same format

**IES is a specification (rules + formats), NOT a software product.** You build software that follows these rules.

### Real-World Analogy

| Without IES (Today) | With IES (Future) |
|---|---|
| Every state's tariff is a PDF. Every billing vendor reads it differently. Bills don't match. | Tariff is a JSON file. Any billing system reads it. Same input = same output. Always. |
| DISCOM files ARR petition as Excel + PDF. Regulator manually validates. | DISCOM submits structured JSON. Auto-validated. Receipt issued. |
| Your electricity data is trapped inside DISCOM. You can't share it with a solar company. | You hold a digital credential (like Aadhaar for electricity). You share it with whoever you want. |

---

## 2. The Problem IES Solves

India's power sector has **5 interconnected data problems**:

### Problem 1: Regulatory filings are PDFs
DISCOMs file ARR (Annual Revenue Requirement) petitions to SERCs (State Electricity Regulatory Commissions) via Excel, PDFs, portal uploads. No standard schema, no digital signature, no way to verify if data was tampered.

### Problem 2: Tariffs are ambiguous
India has **thousands** of unique tariff configurations across states. Each exists as paragraphs in PDF tariff orders. Every billing vendor independently interprets and codes the logic — causing:
- **Interpretation drift** (two systems compute different bills for same usage)
- **Slow rollout** (months to implement a new tariff order)
- **No audit trail** (can't prove your bill was calculated correctly)

### Problem 3: Smart meter data has no standard
India is deploying **250 million smart meters**. But:
- Different AMISPs (Advanced Metering Infrastructure Service Providers) use different formats
- No standard quality flags (is this reading estimated? missing? measured?)
- No way to prove data wasn't tampered with

### Problem 4: Consumer data is trapped
Your electricity consumption data sits inside the DISCOM's systems. You can't easily:
- Share it with a solar company to get a quote
- Carry it to a new DISCOM if you move
- Use it to participate in demand response programs

### Problem 5: No standard discovery
If you want to find out what tariff applies in a particular area, or what DER assets are connected to a particular transformer, there's no standard way to discover that information.

**IES says: These are ALL the same problem — the sector needs a unified data exchange specification.**

---

## 3. The 3 Use Cases Explained Simply

### Use Case A: Regulatory Data Exchange
**Who:** DISCOMs (electricity distribution companies) and SERCs (state regulators)

**What happens today:** DISCOM creates ARR petition (spreadsheets, PDFs) → uploads to regulator portal → regulator manually validates → back-and-forth over months → order passed as PDF

**What IES wants:** DISCOM creates structured JSON filing → submits via API → auto-validated against schema → digital receipt issued → accepted data becomes a public disclosure (minus sensitive bits)

**Complexity: Medium** — needs auth, filing schema, validation rules, receipt generation, disclosure pipeline

### Use Case B: Machine Readable Policies (Tariff as Code) -- OUR CHOICE
**Who:** Regulators (publish tariffs), billing systems (execute tariffs), consumers (verify bills)

**What happens today:** SERC issues tariff order as 100-page PDF → every billing vendor reads it → each one codes it differently → different bills for same usage → no way to verify

**What IES wants:** Tariff order → structured JSON "policy pack" → any billing system loads it → same input = same output → test vectors prove conformance → published publicly for anyone to use

**Complexity: Simplest** — no auth needed (public data), clear input/output, deterministic logic

### Use Case C: Meter Data Quality & Exchange
**Who:** AMISPs (meter companies), DISCOMs, consumers, VAS providers

**What happens today:** Smart meters send data → different formats per AMISP → quality issues (missing reads, estimates) → no provenance → consumer can't access their own data

**What IES wants:** Standard meter data format → quality flags per reading → signed data batches → credential-gated consumer access

**Complexity: Medium-High** — needs credential flows, quality validation, streaming data

---

## 4. Our Choice: Machine Readable Policies (Tariff as Code)

### Why This is Perfect For Us

1. **Public data** — no complex authentication/consent flows
2. **Deterministic** — given same tariff + same meter data = same bill. Always. Easy to test and demo.
3. **Schemas already exist** — the repo has working examples
4. **Clear role split** — Shubham (domain expert) interprets tariff orders, Aditya codes the engine
5. **Impressive demo** — "We took a real tariff order and made it machine-executable. Here's proof two independent systems get identical results."

### What's a "Policy Pack"?

A **Policy Pack** is a JSON file that contains:
- The tariff structure (slab-based, Time-of-Use, hybrid, etc.)
- The actual rates (e.g., 0-200 units: Rs 4.50/kWh, 201-400: Rs 6.50/kWh)
- Time-of-Use adjustments (e.g., 6-10 AM: +20% surcharge, 11 PM-5 AM: -10% discount)
- Metadata (who issued it, when, which state, which consumer category)

Think of it like this:
```
PDF Tariff Order (human readable)
        ↓ [Our Parser]
Policy Pack JSON (machine readable)
        ↓ [Our Billing Engine]
Bill Calculation (deterministic, verifiable)
```

---

## 5. Understanding the IES Infrastructure They Provide

### 5.1 JSON Schemas — "The Rules for Data Format"

**What:** JSON Schema files that define the exact structure of every data object. Like a form template — it says what fields are required, what types they must be, what values are allowed.

**Analogy:** If you're filling a government form, the schema is the blank form itself — it tells you "Name: [string, required]", "Age: [number, min 0]", "State: [one of: Karnataka, Delhi, ...]"

**How we use it:** Our policy pack JSON must conform to the `IES_Program` schema. We validate our output against it. If it passes, our tariff is spec-compliant.

**Key schemas for us:**
| Schema | What it defines | Our use |
|---|---|---|
| `IES_Program` | A tariff/policy definition | Our main output — the policy pack |
| `IES_Attribute` | A flexible key-value pair inside a program | Slab definitions, ToU slots, etc. |
| `TOU_Adjustment` | A time-of-use surcharge/discount slot | Individual ToU rules |
| `IES_Report` | A telemetry/meter data report | Input to our billing engine |

### 5.2 Credential Services — "Digital Identity & Trust"

**What:** A service that issues and verifies **W3C Verifiable Credentials** — think of these as tamper-proof digital certificates.

**Analogy:** Like Aadhaar for the energy world.
- A **Verifiable Credential (VC)** is like a digitally signed document that proves something about you. E.g., "This person is a DISCOM officer" or "This consumer has meter #XYZ at address ABC"
- The **issuer** signs it cryptographically (like a digital stamp)
- Anyone can **verify** the signature without calling the issuer
- Credentials can be **revoked** (like cancelling a passport)

**Components:**
- **Issuer DID** (Decentralized Identifier): A unique ID for the organization issuing credentials (e.g., `did:web:bescom.karnataka.gov.in`)
- **Schema**: Defines what fields a credential contains
- **Proof**: A cryptographic signature (Ed25519) that proves the credential is authentic

**How we use it (minimal for our use case):**
For Tariff as Code, we need credentials mainly to **sign our policy pack** — proving it was issued by an authorized entity. The IES credential service handles the crypto. We just call their API:
1. `POST /credential/credentials/issue` → get a signed credential
2. `GET /credential/credentials/{id}/verify` → verify it's authentic

### 5.3 DeDi (Decentralised Directory) — "The Phone Book"

**What:** A decentralized directory where entities register themselves and their data. Think of it as a **DNS for energy data** — it maps "who has what data" to "where to find it."

**Analogy:** Like Google Maps for data. You register your restaurant (data) on Maps (DeDi) with your address (URL), menu (schema), and ratings (attestation status). Anyone can find you.

**How it works:**
1. **Register once**: You tell DeDi "I am Renewalytics, here's my public key, here's the URL where my tariff policy packs are hosted"
2. **Publish catalog**: You publish a catalog file (JSON) listing all your published datasets
3. **Others discover**: Anyone can search DeDi → find your entry → fetch your data from YOUR server

**Key point:** DeDi does NOT store your data. It only stores the pointer (URL) to where your data lives. Data stays with you.

**How we use it:**
1. Register our entity in DeDi
2. Publish our tariff policy pack to our own endpoint
3. Register the policy pack in DeDi with: URL, schema reference, content hash (SHA-256)
4. Others can discover and fetch it

### 5.4 BECKN Gateways — "The Message Router"

**What:** Pre-built gateway services that handle the IES request-callback lifecycle for **private** data exchange.

**Analogy:** Like a postal service. When DISCOM A wants to send private data to Regulator B:
1. A sends a request to the BECKN gateway ("I want to send this filing")
2. Gateway routes it to B
3. B processes it and sends a callback ("Received, here's your receipt")

**The BECKN protocol follows a pattern:**
```
Requester → /search     → Provider    (I'm looking for X)
Provider  → /on_search  → Requester   (Here's what matches)
Requester → /confirm    → Provider    (I want this one, here's my credential)
Provider  → /on_confirm → Requester   (Confirmed, here's the receipt)
Provider  → /on_status  → Requester   (Here's the data, streaming...)
```

**How we use it (minimal):**
For Tariff as Code (public data), we **don't need BECKN gateways** directly. Policy packs are public — anyone fetches them directly from our URL. BECKN is mainly for private data exchange.

However, if asked in demo: "How would a billing system discover and subscribe to tariff updates?" — BECKN search/subscribe pattern is the answer.

### 5.5 Sample/Synthetic Data — "Test Inputs"

**What:** Realistic datasets for each use case provided by IES before Day 1:
- ARR filing data (for regulatory use case)
- Structured tariff orders (for our use case)
- Interval meter data with realistic imperfections (missing reads, estimated values, anomalies)

**How we use it:**
- Input tariff data to test our parser
- Input meter readings to test our billing engine
- Use imperfect meter data to show our engine handles edge cases (missing readings, estimates)

### 5.6 What is "Masking"?

**What:** Data masking means hiding or obscuring sensitive information while keeping the data usable.

**Examples in IES:**
- `maskedIdNumber: "XXXX-XXXX-4523"` — only last 4 digits of Aadhaar shown
- `METER_MASK_001` — a meter's real ID is hidden behind a pseudonym
- Aggregated reports show totals without revealing individual consumer data

**Why:** Privacy. You might need to share meter data for grid planning, but you don't want to expose individual consumer identities.

**For our use case:** Not directly relevant. Tariff data is public. But if asked, explain that when meter data feeds into billing, individual readings can be masked while still allowing aggregate verification.

---

## 6. Every File in the Repo — Explained

### Folder: `ies-docs-main/architecture/`
These define the **8 building blocks** of IES. Think of them as the "theory" behind everything.

| File | What it is | Relevance to us |
|---|---|---|
| `01_Energy_resource.md` | Defines what an "energy resource" is (solar panel, meter, EV, battery, etc.) | Low — we don't work with physical resources |
| `02_Energy_Resource_Address.md` | Unique IDs for energy resources (like domain names for devices) | Low |
| `03_Energy_Credentials.md` | Digital attestations (W3C Verifiable Credentials) | Medium — we sign our policy pack |
| `04_Energy_registries.md` | Authoritative directories (root of trust) | Medium — DeDi is a registry |
| `05_Energy_Intent.md` | "I want X energy at Y price" — the demand side | Low |
| `06_Energy_catalogue.md` | "I offer X energy at Y price" — the supply side | Low |
| `07_Energy_Contract.md` | When intent matches catalogue → agreement formed | Low |
| `08_Energy_policy_as_code.md` | **HIGH** — Machine-readable policy. This is our core concept. | **High** |

### Folder: `ies-docs-main/implementation-guides/data_exchange/`
This is the **main spec** for data exchange.

| File | What it is | Relevance |
|---|---|---|
| `README.md` | Complete data exchange architecture — public vs private, schemas, trust model | **Must read** |
| `data_exchange_summary.md` | Shorter summary of the architecture | **Must read** |
| `data_exchange_p2p_trade.md` | How P2P trading extends the data format | Low |
| `data_exchange_der_visibility.md` | DER asset registry and telemetry | Low |
| `ies_context.jsonld` | **JSON-LD context file** — maps field names to semantic URIs | **Must use** — we reference this in our policy pack |
| `examples/tariff_specification_example.jsonld` | **EXAMPLE of exactly what we build** | **Critical** — our template |
| `examples/telemetry_report_example.jsonld` | Example meter data report | **Important** — input to our billing engine |

### Folder: `ies-docs-main/implementation-guides/data_exchange/openapi/`
Formal schema definitions.

| File | What it is | Relevance |
|---|---|---|
| `ies_data_exchange.yaml` | OpenAPI spec defining IES schemas | **Critical** — our validation source |
| `openadr3.yaml` | The OpenADR 3.0 base spec that IES extends | Reference — understand the base |
| `extracted/IES_Program.schema.json` | **Our main schema** — structure of a policy pack | **Critical** |
| `extracted/IES_Attribute.schema.json` | Schema for flexible attributes (slabs, ToU) | **Critical** |
| `extracted/IES_Report.schema.json` | Schema for meter data reports | **Important** — billing input |
| `extracted/TOU_Adjustment.schema.json` | Schema for Time-of-Use adjustments | **Critical** |

### Folder: `ies-specs-main/energy-credentials/examples/`
Example Verifiable Credentials.

| File | What it is | Relevance |
|---|---|---|
| `utility-customer-vc.json` | "This person is a customer of BESCOM" | Low (but good to understand VC format) |
| `consumption-profile-vc.json` | Customer's load profile and tariff category | Medium |
| `generation-profile-vc.json` | Prosumer's solar installation details | Low |
| `storage-profile-vc.json` | Battery storage system details | Low |
| `program-enrollment-vc.json` | Customer enrolled in ToD tariff program | Medium |
| `meter-data-vc.json` | 15-minute interval meter readings as a VC | **Important** — understand meter data format |
| `billing-summary-vc.json` | Monthly billing data with line items | **Important** — our billing engine should produce compatible output |

### Folder: `ies-docs-main/implementation-guides/energy_credentials/`
| File | What it is | Relevance |
|---|---|---|
| `digilocker_integration_simplified.md` | How DISCOMs integrate with DigiLocker to issue credentials | Low for our use case, but impressive if referenced |

---

## 7. Schema Deep Dive — What Each Schema Means

### 7.1 IES_Program (Our Policy Pack)

This is **THE** schema we build against. It represents a tariff specification.

```
IES_Program
├── @context          → Points to ies_context.jsonld (semantic meaning)
├── id                → Unique ID like "prog-ies-tariff-tou-001"
├── createdDateTime   → When this policy was created
├── modificationDateTime → When last modified
├── objectType        → Always "PROGRAM"
├── programName       → Human-readable name, e.g. "Delhi_Residential_Hybrid_TOU"
├── attributes[]      → Array of IES_Attribute objects (THIS IS WHERE TARIFF LIVES)
│   ├── TARIFF_STRUCTURE  → "TELESCOPIC" / "HYBRID_TOU_SLAB" / "NON_TELESCOPIC"
│   ├── SLAB_DEFINITION   → ["0-200:4.50", "201-400:6.50", "401-plus:8.00"]
│   ├── TOU_CAPABILITIES  → ["TIME_OF_USE_ENABLED"]
│   └── TOU_SLOT          → Array of TOU_Adjustment objects
│       ├── timeSlot  → "06:00:00-10:00:00"
│       ├── slotType  → "SURCHARGE" or "DISCOUNT"
│       ├── value     → 20 (meaning 20%)
│       └── unit      → "PERCENT" or "INR_PER_KWH"
└── payloadDescriptors → Describes what kind of events this program deals with
    └── EVENT_PAYLOAD_DESCRIPTOR with payloadType "PRICE", units "KWH", currency "INR"
```

### 7.2 Understanding Tariff Structures

**Telescopic (Slab-based):**
Like income tax slabs. You pay different rates for different consumption ranges:
```
First 200 units:   Rs 4.50/kWh
Next 200 units:    Rs 6.50/kWh
Above 400 units:   Rs 8.00/kWh

Example: 500 units consumed
= (200 × 4.50) + (200 × 6.50) + (100 × 8.00)
= 900 + 1300 + 800
= Rs 3,000
```

**Non-Telescopic:**
Your entire consumption is billed at the rate of the slab you fall into:
```
0-200 units:   Rs 4.50/kWh
201-400 units: Rs 6.50/kWh
401+ units:    Rs 8.00/kWh

Example: 500 units consumed → falls in 401+ slab
= 500 × 8.00
= Rs 4,000
```

**Time-of-Use (ToU):**
Rates change based on time of day:
```
Peak Morning (6 AM - 10 AM):    +20% surcharge
Peak Evening (6 PM - 10 PM):    +25% surcharge
Off-Peak Night (11 PM - 5 AM):  -10% discount
Normal hours:                    base rate
```

**Hybrid (Slab + ToU):**
First calculate the slab-based rate, then apply ToU adjustments based on when the consumption happened. This is the most common real-world scenario and what the example in the repo shows.

### 7.3 IES_Report (Meter Data Input)

This is the **input** to our billing engine — actual meter readings.

```
IES_Report
├── @context
├── id
├── objectType          → "REPORT"
├── reportName          → e.g. "Complex_Audit_Telemetry_with_Aggregation"
├── clientName          → Who submitted this report
├── clientID            → Authenticated ID
├── eventID             → Links to a specific program/event
├── payloadDescriptors  → Describes the data types in this report
│   ├── USAGE (KWH)
│   └── DATA_QUALITY (FLAG)
└── resources[]         → Array of resources (meters/substations)
    ├── resourceName    → "METER_IND_001"
    ├── intervalPeriod  → Base time period (e.g., 15-min intervals starting at 8 AM)
    └── intervals[]     → Actual readings
        ├── id          → Interval identifier
        └── payloads[]  → The actual data
            ├── type: "USAGE", values: [3.10]        → 3.10 kWh consumed
            └── type: "DATA_QUALITY", values: ["VALID"]  → This reading is confirmed good
```

**DATA_QUALITY values:**
| Value | Meaning |
|---|---|
| `VALID` | Confirmed real measurement |
| `ESTIMATED` | Meter didn't report; value was estimated |
| `MISSING` | No data at all for this interval |
| `BAD` | Sensor reported but data is unreliable |

### 7.4 JSON-LD Context (`ies_context.jsonld`)

**What:** A mapping file that gives semantic meaning to every field name.

**Why it matters:** When you write `"objectType": "PROGRAM"`, JSON-LD context maps this to `"oadr:Program"` — a globally unique identifier. This means ANY system in the world can understand your data without needing a shared database or prior agreement.

**How we use it:** Just add `"@context": "../ies_context.jsonld"` (or the public URL) at the top of our policy pack. That's it. The context file does the rest.

### 7.5 Verifiable Credentials (VCs) — Structure

A VC looks like this:
```json
{
  "@context": ["https://www.w3.org/2018/credentials/v1", ...],
  "id": "urn:uuid:...",
  "type": ["VerifiableCredential", "UtilityCustomerCredential"],
  "issuer": {
    "id": "did:web:bescom.karnataka.gov.in",    ← WHO issued it
    "name": "BESCOM"
  },
  "issuanceDate": "2025-01-15T10:30:00Z",
  "credentialSubject": {
    "id": "did:example:consumer:priya123",       ← WHO is it about
    "consumerNumber": "BESCOM-2025-MR4-567890",
    "fullName": "Priya Sharma",
    ...
  },
  "proof": {                                     ← CRYPTOGRAPHIC PROOF
    "type": "Ed25519Signature2020",
    "proofValue": "z58DAdFfa9SkqZMVPxAQpic7..."  ← Digital signature
  }
}
```

**The three parts of every VC:**
1. **Who issued it** (issuer DID)
2. **What it claims** (credentialSubject)
3. **Proof it's real** (cryptographic signature)

---

## 8. End-to-End Flow — What We Build

### The Complete Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    INPUTS                                     │
│  1. Tariff Order (PDF/text) ← Shubham interprets this        │
│  2. Meter Data (IES_Report JSON) ← sample data from IES      │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              COMPONENT 1: TARIFF PARSER                       │
│                                                               │
│  Input:  Tariff order text/structured data                    │
│  Output: IES_Program JSON (the "Policy Pack")                 │
│                                                               │
│  What it does:                                                │
│  - Reads tariff rules (slabs, ToU, fixed charges)             │
│  - Maps them to IES_Attribute objects                          │
│  - Validates output against IES_Program schema                │
│  - Computes SHA-256 content hash                              │
│                                                               │
│  Example output: See tariff_specification_example.jsonld       │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              COMPONENT 2: BILLING ENGINE                       │
│                                                               │
│  Input:  Policy Pack (IES_Program) + Meter Data (IES_Report)  │
│  Output: Computed bill with line items                         │
│                                                               │
│  What it does:                                                │
│  - Loads the policy pack                                      │
│  - Reads meter intervals (15-min readings)                    │
│  - For each reading:                                          │
│    → Determines time slot (peak/off-peak/normal)              │
│    → Applies slab rate + ToU adjustment                       │
│  - Sums up total bill with breakdown                          │
│  - DETERMINISTIC: same inputs = same output, always           │
│                                                               │
│  Example calculation:                                         │
│  Meter reads: 3.1 kWh at 9 AM (peak morning, +20%)           │
│  Slab rate: Rs 4.50/kWh (first 200 units)                    │
│  Bill = 3.1 × 4.50 × 1.20 = Rs 16.74                        │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              COMPONENT 3: TEST VECTORS                         │
│                                                               │
│  A set of input/output pairs that prove conformance:          │
│                                                               │
│  Test 1: 150 units, no ToU → Rs 675.00                        │
│  Test 2: 350 units, peak hours → Rs X                         │
│  Test 3: 0 units → Rs 0.00 (+ fixed charge?)                 │
│  Test 4: Missing meter reading → handled gracefully           │
│                                                               │
│  WHY: If another team loads our policy pack into THEIR         │
│  billing engine and gets the SAME outputs, the spec works.    │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              COMPONENT 4: PUBLIC PUBLISHING                    │
│                                                               │
│  1. Host the policy pack JSON at a URL                        │
│  2. Compute SHA-256 hash of the policy pack                   │
│  3. Register in DeDi directory:                               │
│     - Entity: "Renewalytics"                                  │
│     - Dataset: "Delhi_Residential_Hybrid_TOU"                 │
│     - URL: "https://our-endpoint/policies/delhi-res-tou.json" │
│     - Schema: "IES_Program"                                   │
│     - Hash: "sha256:a1b2c3..."                                │
│     - License: "public"                                       │
│  4. Anyone can now discover → fetch → verify → use it         │
└─────────────────────────────────────────────────────────────┘
```

### What the Demo Looks Like (Day 3)

1. **"Here's a tariff order"** → Show PDF/text of a real Delhi residential tariff
2. **"Here's our parser"** → Run it → produces IES_Program JSON → validated against schema
3. **"Here's our billing engine"** → Feed policy pack + sample meter data → produces bill
4. **"Here's proof it's deterministic"** → Run test vectors → all pass
5. **"Here's it published"** → Show DeDi registration → anyone can discover it
6. **"Here's cross-team interop"** (bonus) → Another team's billing engine loads our policy pack → same results

---

## 9. Day-by-Day Execution Plan

### Pre-Day 1 (April 14, evening)
- [ ] Set up Python project with FastAPI or Flask
- [ ] Install jsonschema library for validation
- [ ] Copy all IES schemas into project
- [ ] Write a basic "hello world" API that returns a hardcoded policy pack
- [ ] Study the `tariff_specification_example.jsonld` — understand every field

### Day 1 (April 15)
**Morning: Tariff Parser**
- [ ] Take a sample tariff order (IES will provide, or use Delhi/Karnataka as reference)
- [ ] Build parser that produces valid IES_Program JSON
- [ ] Add schema validation (validate against IES_Program.schema.json)
- [ ] Add SHA-256 content hash computation

**Afternoon: Billing Engine**
- [ ] Build billing logic: slab calculation
- [ ] Add ToU adjustment logic (time-based surcharge/discount)
- [ ] Test with sample meter data (telemetry_report_example.jsonld)
- [ ] Verify determinism: run same input twice → identical output

### Day 2 (April 16)
**Morning: Test Vectors + Edge Cases**
- [ ] Create test vector suite (10-15 test cases)
- [ ] Handle edge cases: missing readings, estimated data, zero consumption
- [ ] Handle non-telescopic and telescopic slab types
- [ ] Build a simple API endpoint: POST /calculate-bill

**Afternoon: Publishing + Polish**
- [ ] Register entity in DeDi (IES will guide)
- [ ] Publish policy pack to an endpoint
- [ ] Register in DeDi with hash + schema reference
- [ ] Build a simple web UI (optional, nice to have) to visualize tariff and bill

### Day 3 (April 17)
**Morning: Demo Prep**
- [ ] End-to-end dry run
- [ ] Prepare slides (5 min max)
- [ ] Try cross-team interop if possible

**Afternoon: Present**
- [ ] Demo the flow
- [ ] Show test vectors passing
- [ ] Show DeDi discovery
- [ ] Answer questions on scalability (see section 10)

---

## 10. Scalability & Architecture Talking Points

If judges/reviewers ask "how does this scale?":

### Policy Packs are Static & Cacheable
- A tariff doesn't change every second — it changes maybe 1-2 times per year
- Policy packs are JSON files → put them on a CDN → infinite read scalability
- Content hash means you can cache aggressively — if hash matches, data hasn't changed

### Billing Engine is Stateless
- Takes (policy pack + meter readings) → returns bill
- No database needed for computation
- Pure function → horizontally scalable → run 1000 instances if needed
- Could even run client-side (in the consumer's app)

### JSON-LD Enables Federation
- No shared database needed between states
- Each state publishes its own policy packs
- Any system can read any state's tariff because they share the same semantic context
- Like how any browser can read any website — same HTML standard, different content

### Content Hashes Enable Offline Verification
- SHA-256 hash of the policy pack is published in DeDi
- You can download the policy pack, compute its hash, and verify it matches
- No need to call any central server — verification is local and instant
- Tamper-proof: if anyone changes even one character, the hash won't match

### Schema Extensibility
- OpenADR 3.0 attribute pattern allows new tariff types without breaking existing ones
- Today: SLAB + ToU. Tomorrow: seasonal rates, EV charging rates, solar feed-in tariffs
- New attribute types can be added without changing the core schema
- Unknown attributes are preserved and passed through (graceful handling)

### OpenADR 3.0 Compliance
- IES doesn't reinvent the wheel — it extends the international OpenADR 3.0 standard
- Any OpenADR-compliant system can understand the base structure
- IES adds India-specific extensions (slab billing, ToU adjustments in INR)
- Global interoperability path built in

---

## Quick Reference Card

### Key URLs (Will be provided by IES team)
| Service | What | We need it for |
|---|---|---|
| IES Credential Service | Issues & verifies VCs | Signing our policy pack |
| DeDi Directory | Entity & data registration | Publishing our policy pack |
| BECKN Gateway | Request-callback routing | Only if doing private exchange |
| IES Sandbox | Test environment | Testing everything |

### Key Terms Cheat Sheet
| Term | Meaning |
|---|---|
| **DISCOM** | Distribution Company (state electricity provider) |
| **SERC** | State Electricity Regulatory Commission |
| **CERC** | Central Electricity Regulatory Commission |
| **ARR** | Annual Revenue Requirement (what DISCOM files to justify tariffs) |
| **AMISP** | Advanced Metering Infrastructure Service Provider (smart meter company) |
| **DER** | Distributed Energy Resource (solar panels, batteries, etc.) |
| **VEN** | Virtual End Node (a device/site in OpenADR that receives signals) |
| **VTN** | Virtual Top Node (the server that sends signals to VENs) |
| **ToU/ToD** | Time of Use / Time of Day (same concept) |
| **VC** | Verifiable Credential (digital tamper-proof certificate) |
| **DID** | Decentralized Identifier (unique ID like did:web:bescom.gov.in) |
| **DeDi** | Decentralised Directory |
| **JSON-LD** | JSON with Linked Data — JSON that carries semantic context |
| **OpenADR** | Open Automated Demand Response — international standard IES extends |
| **CIM** | Common Information Model — IEC standard for power system data |
| **BECKN** | Open protocol for decentralized commerce (used for private exchange) |
| **Policy Pack** | Machine-readable tariff specification (what we build) |
| **Test Vector** | Input/output pair proving deterministic execution |
| **Content Hash** | SHA-256 fingerprint of data for integrity verification |
| **Prosumer** | Producer + Consumer (e.g., household with solar panels) |

---

*Created for IES Bootcamp April 15-17, 2026 | Renewalytics Team*
