# Beckn, ONIX & DeDi — Complete Explanation

## Two Versions Inside This Document

- **Version 1:** Plain English explanation with real Indian energy examples
- **Version 2:** Every term defined as a glossary with what it means for us

---

# VERSION 1: The Full Explanation With Energy Examples

---

## The Real Problem First

Today, if BESCOM (Bangalore's DISCOM) wants to get the latest tariff order from KERC (Karnataka's regulator), this is what happens:

```
BESCOM employee opens browser
→ Goes to kerc.karnataka.gov.in
→ Hunts for the right PDF
→ Downloads "Tariff Order FY2024-25.pdf" (87 pages)
→ Reads it manually
→ Calls their IT vendor
→ Vendor codes the slab rates into billing software
→ 3 months later, billing system is updated
→ Meanwhile another vendor coded it differently
→ Two consumers with same usage get different bills
```

Now imagine there are **28 states**, each with **3-5 DISCOMs**, each with **multiple consumer categories**. Every single one does this PDF-reading-and-manual-coding dance independently.

**IES says: what if the tariff was a downloadable JSON file, and any billing system could fetch it automatically and compute bills identically?**

That's where Beckn, ONIX, and DeDi come in. They are the **delivery infrastructure** that makes this possible.

---

## DeDi = The National Energy Directory

### What It Is

Think of DeDi as **a national register where every energy entity lists itself and what data it has.**

In the real world, if you want to find KERC's tariff order, you google it, hunt through their website, maybe find an outdated link. There's no standard place to look.

**DeDi fixes this.** Every entity registers once:

```
DeDi Directory (National Register of Energy Entities)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Entity: KERC (Karnataka Electricity Regulatory Commission)
  Role: Regulator
  Data available: Tariff orders, compliance templates
  Endpoint: https://api.kerc.karnataka.gov.in/ies/
  Public Key: [for verifying their signatures]

Entity: DERC (Delhi Electricity Regulatory Commission)
  Role: Regulator
  Data available: Tariff orders, ARR templates
  Endpoint: https://api.derc.gov.in/ies/
  Public Key: [for verifying their signatures]

Entity: BESCOM (Bangalore Electricity Supply Company)
  Role: DISCOM
  Data available: Consumer data, meter data, filings
  Endpoint: https://api.bescom.co.in/ies/
  Public Key: [for verifying their signatures]

Entity: TPDDL (Tata Power Delhi Distribution)
  Role: DISCOM
  Data available: Consumer data, meter data, filings
  Endpoint: https://api.tpddl.com/ies/
  Public Key: [for verifying their signatures]

Entity: Renewalytics
  Role: Technology Service Provider
  Data available: Tariff intelligence, billing engine
  Endpoint: https://api.renewalytics.in/ies/
  Public Key: [for verifying our signatures]
```

**Now any system in India can look up DeDi and find:**
- Who publishes tariff data? → KERC, DERC, MERC, etc.
- Where is their endpoint? → the URL
- How do I verify it's really them? → their public key

### At the Bootcamp

IES runs a DeDi instance at `dedi.global`. They register mock services (mock-policy-registry, mock-serc, mock-amisp). We register Renewalytics. Then everyone can find everyone.

### Real India Example

```
Scenario: A new billing startup in Pune wants to serve customers in 5 states.

WITHOUT DeDi:
  → Google "KERC tariff order" → find some PDF
  → Google "DERC tariff order" → find another PDF
  → Google "MERC tariff order" → find another PDF
  → Each website has different layout, different format
  → Some links are broken
  → No way to verify if the PDF is the latest version
  → 5 states = 5 different painful processes

WITH DeDi:
  → Query DeDi: "Give me all regulators who publish tariff data"
  → DeDi returns:
      KERC → https://api.kerc.karnataka.gov.in/ies/catalog
      DERC → https://api.derc.gov.in/ies/catalog
      MERC → https://api.merc.gov.in/ies/catalog
      UPERC → https://api.uperc.gov.in/ies/catalog
      TNERC → https://api.tnerc.gov.in/ies/catalog
  → Fetch each catalog → get JSON policy packs
  → Verify hashes → guaranteed authentic
  → 5 states in 5 seconds, not 5 weeks
```

---

## Beckn Protocol = The Standard Way Energy Entities Talk

### What It Is

Today, every DISCOM has its own portal, its own API format, its own login system. If you want tariff data from 5 states, you deal with 5 completely different systems.

**Beckn is a standard conversation pattern.** Every entity speaks the same language. It defines a simple request-response flow that works for ANY type of data exchange.

### The Pattern

Every Beckn conversation follows this pattern:

```
STEP 1: search / on_search     →  "What do you have?" / "Here's what I have"
STEP 2: confirm / on_confirm   →  "I want this" / "Here you go + receipt"
STEP 3: status / on_status     →  "Any updates?" / "Here's the latest"
```

That's it. Three steps. Works for tariffs, filings, meter data, everything.

### Real Example 1: Renewalytics Fetching Delhi's Tariff

```
Renewalytics (us)                      DERC Policy Registry
━━━━━━━━━━━━━━━━                      ━━━━━━━━━━━━━━━━━━━

"Show me available tariff              /search
 policies for Delhi residential"  ──►  { intent: "Delhi LT Domestic tariff" }

                                  ◄──  /on_search
"Here are 3 policy packs:             { catalog: [
 1. Delhi_LT_Domestic_TOU               {name: "Delhi_LT_Domestic_TOU",
 2. Delhi_LT_Commercial                  hash: "af0e09...",
 3. Delhi_HT_Industrial"                 url: "https://..."},
                                         ...
                                       ]}

"I want #1, here's my                 /confirm
 credential proving I'm a             { item: "Delhi_LT_Domestic_TOU",
 registered tech provider"        ──►    credential: "..." }

                                  ◄──  /on_confirm
"Confirmed. Here's the policy          { policy_pack: {...},
 pack with SHA-256 hash.                 hash: "af0e09...",
 Verify it."                             receipt: "..." }
```

**What just happened:**
1. We asked the registry what tariffs are available
2. It told us there are 3 policy packs
3. We said "give me Delhi residential" and proved we're a legit entity
4. It gave us the policy pack JSON + a hash to verify authenticity
5. We verify the hash and run it through our billing engine

### Real Example 2: BESCOM Filing ARR to KERC

```
BESCOM (DISCOM)                        KERC (Regulator)
━━━━━━━━━━━━━━                        ━━━━━━━━━━━━━━━━

"I want to file my ARR                /search
 petition for FY2026-27"          ──►  { intent: "ARR filing submission" }

                                  ◄──  /on_search
"Here are the filing templates         { catalog: [
 and requirements"                       {name: "ARR_Template_FY2627",
                                          schema: "IES_Filing"} ]}

"Here's our complete filing            /confirm
 with digital signature and            { filing_data: {...},
 content hash"                    ──►    signature: "...",
                                         hash: "b3c4d5..." }

                                  ◄──  /on_confirm
"Filing received. Validation           { receipt: "...",
 passed. Here's your receipt.            status: "ACCEPTED",
 Receipt hash: e6f7g8..."               validation_report: {...} }
```

**What just happened:**
1. BESCOM told KERC "I want to submit my ARR filing"
2. KERC sent back the template and requirements
3. BESCOM submitted the actual filing with a digital signature
4. KERC validated it, accepted it, and issued a receipt
5. That receipt is proof the filing was accepted — timestamped, hashed, verifiable

### Real Example 3: Consumer Getting Their Meter Data

```
Consumer App                           AMISP (Meter Company)
━━━━━━━━━━━━                          ━━━━━━━━━━━━━━━━━━━━━

"Show me meter data for                /search
 consumer BESCOM-2025-567890"     ──►  { intent: "meter data",
                                         consumer: "BESCOM-2025-567890" }

                                  ◄──  /on_search
"Found. Need consent credential"       { requires: "consumer_consent_VC" }

"Here's my consent credential          /confirm
 and verified identity"           ──►  { credential: "...",
                                         consent: "..." }

                                  ◄──  /on_status (streaming)
"Here's your April meter data"         { meter_data: [
                                         {time: "08:00", kwh: 3.1, quality: "VALID"},
                                         {time: "08:15", kwh: 2.9, quality: "VALID"},
                                         {time: "08:30", kwh: 0.0, quality: "MISSING"},
                                         ...
                                       ]}
```

**What just happened:**
1. A consumer app asked the AMISP for meter data
2. AMISP said "I need the consumer's consent credential first"
3. App provided the consent credential (proving the consumer agreed to share)
4. AMISP streamed the meter data back — with quality flags per reading

**The pattern is always the same:** search → on_search → confirm → on_confirm. Whether it's tariffs, filings, or meter data. That's the power of Beckn — one protocol for all energy data exchange.

---

## ONIX = Your Adapter to the Beckn Network

### What It Is

You don't write Beckn messages by hand. That would be like writing raw network packets instead of using a web browser.

**ONIX is the software that does the Beckn protocol work for you.** It runs on your laptop as a Docker container.

### What ONIX Does For You

```
WITHOUT ONIX (you'd have to do all this yourself):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

 1. Format the Beckn message JSON (20+ fields, strict format)
 2. Sign it with your Ed25519 private key
 3. Add timestamp, transaction ID, message ID
 4. Look up DeDi to find recipient's URL
 5. Verify recipient's public key
 6. Send HTTPS POST to recipient
 7. Handle async callback (they reply later, not immediately)
 8. Verify the response signature
 9. Parse the Beckn response envelope
10. Extract the actual data you want

WITH ONIX (what you actually do):
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

 1. Send a simple HTTP POST to localhost:8081
    { "what_i_want": "Delhi tariff policy pack" }

 2. ONIX does steps 1-10 above automatically

 3. You get back the policy pack JSON. Done.
```

### How It Runs

```bash
# Start ONIX (once, it runs in background)
docker compose up -d

# Now ONIX is listening at localhost:8081
# Your Python code talks to it like any normal API
```

```python
import requests

# This is ALL you write. ONIX handles the rest.
response = requests.post("http://localhost:8081/search", json={
    "intent": "Delhi_LT_Domestic tariff policy pack"
})
policy_pack = response.json()
```

### Energy Analogy

Think of ONIX like the **smart meter gateway** in a house:
- The smart meter (your code) generates readings
- The gateway (ONIX) packages them, encrypts them, signs them, and sends them to the DISCOM
- The meter doesn't need to know network protocols — the gateway handles everything

Similarly:
- Your code (tariff engine) does the actual work
- ONIX packages your requests, signs them, routes them via DeDi, and returns responses
- You don't need to know Beckn protocol details — ONIX handles everything

---

## How All Three Work Together — Full Bootcamp Flow

Let's trace the EXACT flow at the bootcamp for our use case (Tariff Intelligence):

```
Step 1: DeDi Lookup
━━━━━━━━━━━━━━━━━━
Our ONIX starts up → connects to DeDi → "Who's registered?"

DeDi responds:
  "mock-policy-registry is at https://sandbox.ies.in/policy-bpp
   Its public key is abc123..."

Now ONIX knows where to send tariff requests.


Step 2: Search for Policy Packs
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Our code → ONIX → mock-policy-registry

  "What tariff policy packs do you have?"

Registry responds (via ONIX back to us):
  "I have:
   - Delhi_LT_Domestic_TOU (hash: af0e09...)
   - Delhi_LT_Commercial (hash: b2c3d4...)
   - Karnataka_LT2a (hash: e5f6g7...)"


Step 3: Download the Policy Pack
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Our code → ONIX → mock-policy-registry

  "Give me Delhi_LT_Domestic_TOU"

Registry responds:
  Here's the full JSON:
  {
    "objectType": "PROGRAM",
    "programName": "Delhi_LT_Domestic_TOU",
    "attributes": [
      {"type": "SLAB_DEFINITION", "values": ["0-200:3.00", "201-400:4.50", ...]},
      {"type": "TOU_SLOT", "values": [{"timeSlot": "06:00:00-10:00:00", ...}]}
    ]
  }


Step 4: Verify Hash (Trust Check)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Our code computes: SHA-256 of the downloaded JSON
Compare with: the hash from Step 2 (af0e09...)

Match?  → Data is authentic. Nobody tampered with it.
No match? → REJECT. Something is wrong. Don't use it.

This is like checking if a medicine's seal is broken.
If the seal is intact (hash matches), you trust it.


Step 5: Run Our Billing Engine
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Our tariff_engine.py takes:
  Input 1: The verified Policy Pack
  Input 2: Sample meter data (IES provides this)

And produces:
  - Bill with line-item breakdown
  - Execution trace (which slab, which ToU slot, per interval)
  - Test vector results (pass/fail)
  - Bill hash (proves determinism)


Step 6: Cross-Team Proof (Day 2)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Another TI team downloads the SAME Policy Pack from the SAME registry.
They run it through THEIR engine.
Both teams compare bill outputs.

If identical → IES specification works.
               Different teams, no coordination, same results.
               That's the whole point of the bootcamp.
```

### Architecture Diagram

```
┌─────────────┐         ┌─────────────┐         ┌─────────────────────┐
│             │         │             │         │                     │
│  DeDi       │◄────────│  ONIX       │────────►│  Mock Policy        │
│  (National  │ lookup  │  (Your      │ deliver │  Registry           │
│   Energy    │         │   adapter)  │         │  (IES runs this)    │
│   Directory)│         │             │         │                     │
│             │         │  Runs on    │         │  Has tariff policy  │
└─────────────┘         │  your laptop│         │  packs for Delhi,   │
                        │  as Docker  │         │  Karnataka, etc.    │
                        └──────▲──────┘         └─────────────────────┘
                               │
                               │ simple HTTP calls
                               │
                        ┌──────┴──────┐
                        │             │
                        │  YOUR CODE  │
                        │             │
                        │  tariff_    │
                        │  engine.py  │
                        │             │
                        │  Parses     │
                        │  policy     │
                        │  pack,      │
                        │  computes   │
                        │  bill,      │
                        │  produces   │
                        │  trace      │
                        └─────────────┘
```

---

## Real India Scale — How This Works Across States

Once IES is live nationally:

```
KERC (Karnataka regulator)
  → Publishes Karnataka tariff as Policy Pack to DeDi
  → Hash: a1b2c3...

DERC (Delhi regulator)
  → Publishes Delhi tariff as Policy Pack to DeDi
  → Hash: d4e5f6...

MERC (Maharashtra regulator)
  → Publishes Maharashtra tariff as Policy Pack to DeDi
  → Hash: g7h8i9...

UPERC (UP regulator)
  → Publishes UP tariff as Policy Pack to DeDi
  → Hash: j1k2l3...

TNERC (Tamil Nadu regulator)
  → Publishes TN tariff as Policy Pack to DeDi
  → Hash: m4n5o6...
```

Now ANY billing company in India:

```
→ Looks up DeDi: "Give me all residential tariffs"
→ Gets list of 28+ state tariff packs
→ Downloads any one
→ Verifies hash
→ Runs through their billing engine
→ Produces correct bill for that state
→ No PDF reading. No manual coding. No interpretation drift.

BESCOM's billing system: loads Karnataka policy pack → bills correctly
TPDDL's billing system:  loads Delhi policy pack → bills correctly
Paytm Electricity:       loads ANY state's policy pack → bills correctly
Our Renewalytics engine: loads ANY policy pack → bills correctly

All producing IDENTICAL bills for the same usage.
Because it's the same Policy Pack. Same math. Same answer.
```

---

# VERSION 2: Every Term Defined (Glossary)

---

## Core IES Terms

### IES (India Energy Stack)
**What:** A national programme under Ministry of Power to create digital public infrastructure for the power sector.
**Real meaning:** A set of rules and formats (not software) that define how energy data should be packaged, exchanged, and verified.
**Analogy:** Like UPI is for payments, IES is for energy data. UPI didn't build a bank — it created rules so banks can talk to each other. IES doesn't build a DISCOM system — it creates rules so DISCOMs, regulators, and apps can exchange data.
**For us:** We build software that follows IES rules. Our tariff engine reads IES-format policy packs and produces IES-compliant billing output.

### DISCOM (Distribution Company)
**What:** The company that delivers electricity to your home and sends you the bill.
**Examples:** BESCOM (Bangalore), TPDDL (Delhi), MSEDCL (Maharashtra), TANGEDCO (Tamil Nadu), UPPCL (UP).
**Why there are many:** Each state has 1-5 DISCOMs. India has ~70 DISCOMs total.
**For us:** DISCOMs are the ones who USE our tariff engine to compute bills. They are also the ones who file ARR petitions to regulators.

### SERC (State Electricity Regulatory Commission)
**What:** The government body in each state that sets electricity tariffs (rates) and approves DISCOM operations.
**Examples:** KERC (Karnataka), DERC (Delhi), MERC (Maharashtra), TNERC (Tamil Nadu), UPERC (UP).
**What they do:** Issue tariff orders (the PDF that says "first 200 units at Rs 3/kWh..."), approve ARR petitions, ensure DISCOMs follow rules.
**For us:** SERCs publish tariff orders. We convert those orders into machine-readable policy packs.

### CERC (Central Electricity Regulatory Commission)
**What:** The national-level regulator. Handles inter-state tariffs and transmission charges.
**For us:** Less relevant — we focus on state-level retail tariffs.

### ARR (Annual Revenue Requirement)
**What:** A petition that DISCOMs file to their SERC every year saying "we need Rs X crores to operate, here's why, and here's what tariff we need to recover it."
**For us:** This is the Regulatory Data Exchange use case. Not our focus, but good to know.

### AMISP (Advanced Metering Infrastructure Service Provider)
**What:** The company that installs and operates smart meters.
**Examples:** IntelliSmart, EESL consortiums, various state-level contractors.
**What they do:** Install smart meters, collect 15-minute interval readings, send data to DISCOMs.
**For us:** AMISPs produce the meter data that feeds into our billing engine. The data comes in IES_Report format.

---

## Beckn Protocol Terms

### Beckn Protocol
**What:** An open standard that defines how two parties exchange data through a standard request-response pattern.
**How it works:** Always follows: search → on_search → confirm → on_confirm → status → on_status.
**Why it exists:** Without Beckn, every DISCOM-to-regulator connection needs custom integration. With Beckn, everyone speaks the same language.
**For us:** Our tariff engine communicates with the policy registry THROUGH Beckn. But we don't write Beckn code — ONIX does it for us.

### BAP (Buyer Application Platform)
**What:** The side that REQUESTS data. The "buyer" in the conversation.
**In our case:** WE are the BAP. We request tariff policy packs.
**In other cases:**
  - A consumer app requesting meter data = BAP
  - A DISCOM requesting filing templates from SERC = BAP
  - A research firm requesting grid data = BAP
**Key point:** "Buyer" doesn't mean paying money. It means "the one who initiates the request."

### BPP (Buyer Provider Platform)
**What:** The side that PROVIDES data. The "seller" in the conversation.
**In our case:** The mock-policy-registry is the BPP. It has tariff policy packs and gives them to us.
**In other cases:**
  - AMISP providing meter data = BPP
  - SERC providing filing templates = BPP
  - DISCOM providing consumer credentials = BPP
**Key point:** "Provider" means "the one who has the data and responds to requests."

### ONIX (Open Network In a boX)
**What:** Middleware software that handles all Beckn protocol complexity for you. Runs as a Docker container on your laptop.
**What it does:**
  1. Takes your simple HTTP request
  2. Formats it into proper Beckn protocol message
  3. Signs it with your private key (proves the message is from you)
  4. Looks up DeDi to find where to send it
  5. Sends it to the right destination
  6. Receives the response
  7. Verifies the response signature
  8. Returns the actual data to you
**For us:** We start ONIX with `docker compose up`. Then our Python code sends simple HTTP requests to `localhost:8081`. ONIX does everything else.
**You do NOT need to understand Beckn message format. ONIX abstracts it away.**

### DeDi (Decentralised Directory)
**What:** A shared registry where all network participants register themselves — their name, their endpoint URL, their public key, and what data they offer.
**How it works:** Like DNS for the internet. When you type "google.com", DNS tells your browser the IP address. When ONIX wants to reach "mock-policy-registry", DeDi tells it the URL.
**For us:** 
  - We register Renewalytics on DeDi (at https://publish.dedi.global/)
  - ONIX looks up DeDi to find the policy registry's URL
  - Other teams look up DeDi to find OUR endpoint (for cross-team interop)

### DDM (Decentralised Data Marketplace)
**What:** A specification built on Beckn for exchanging datasets. Think of it as "Beckn, but specifically for data products."
**For us:** The policy registry operates as a DDM — it lists data products (tariff policy packs) that you can discover, request, and download.

---

## Data & Schema Terms

### Policy Pack / EffectivePolicyObject
**What:** A JSON file that contains a complete, machine-readable tariff specification. This is the IES version of a tariff order.
**What's inside:**
  - Slab definitions (0-200 units: Rs 3.00, 201-400: Rs 4.50, etc.)
  - Time-of-Day overlays (morning peak: +20%, night off-peak: -10%)
  - Test vectors (input/output pairs to verify correct execution)
  - Metadata (who issued it, when, which state, which consumer category)
  - Clause traceability (each rule maps back to the tariff order paragraph)
**For us:** This is what we fetch from the registry, verify, and run through our billing engine.

### TariffPlan
**What:** The slab-rate portion of a Policy Pack.
**Contains:** Consumer category, slab ranges, rate per unit, whether telescopic or non-telescopic.
**Example:** "Delhi LT Domestic: 0-200 @ Rs 3.00, 201-400 @ Rs 4.50, 401-800 @ Rs 6.50"

### ToDOverlay (Time-of-Day Overlay)
**What:** The time-based adjustments that sit ON TOP of the slab rates.
**Contains:** Time slots with surcharges or discounts.
**Example:** "6 AM - 10 AM: +20% surcharge on base slab rate"
**How it works:** First calculate the slab rate, THEN apply the ToD adjustment.

### Telescopic vs Non-Telescopic
**Telescopic (like income tax):**
Each slab is charged independently. If you consume 300 units:
  - First 200 at Rs 3.00 = Rs 600
  - Next 100 at Rs 4.50 = Rs 450
  - Total = Rs 1,050

**Non-Telescopic (flat based on total):**
Your ENTIRE consumption is billed at the rate of the slab you fall into:
  - 300 units falls in 201-400 slab
  - All 300 at Rs 4.50 = Rs 1,350

**Most Indian states use Telescopic.** Some use Non-Telescopic for commercial/industrial.

### IES_Program
**What:** The JSON schema (format definition) for a Policy Pack.
**Fields:** id, objectType ("PROGRAM"), programName, attributes (slabs, ToU), payloadDescriptors.
**For us:** Our tariff engine produces JSON that must conform to this schema. We validate against it.

### IES_Report
**What:** The JSON schema for meter data / telemetry reports.
**Fields:** resources (meters), intervals (time periods), payloads (readings + quality flags).
**For us:** This is the INPUT to our billing engine — actual electricity consumption data.

### IES_Attribute
**What:** A flexible key-value pair inside an IES_Program.
**Types we use:**
  - `TARIFF_STRUCTURE` → "TELESCOPIC" or "HYBRID_TOU_SLAB"
  - `SLAB_DEFINITION` → ["0-200:3.00", "201-400:4.50", ...]
  - `TOU_CAPABILITIES` → ["TIME_OF_USE_ENABLED"]
  - `TOU_SLOT` → array of time-based adjustments

### TOU_Adjustment
**What:** A single Time-of-Use rule.
**Fields:**
  - `timeSlot`: "06:00:00-10:00:00" (when this rule applies)
  - `slotType`: "SURCHARGE" or "DISCOUNT"
  - `value`: 20 (percentage)
  - `unit`: "PERCENT" or "INR_PER_KWH"

### JSON-LD (JSON Linked Data)
**What:** Regular JSON, but with a `@context` field that gives semantic meaning to every field name.
**Why it matters:** When you write `"objectType": "PROGRAM"`, the context maps it to a globally unique identifier `oadr:Program`. This means ANY system in the world can understand your data without prior agreement.
**For us:** We add `"@context": "../ies_context.jsonld"` at the top of our JSON. That's it.

### OpenADR 3.0 (Open Automated Demand Response)
**What:** An international standard for energy demand response communication. IES EXTENDS this standard for India-specific needs.
**For us:** IES schemas (IES_Program, IES_Report) are built ON TOP of OpenADR schemas. We don't need to know OpenADR deeply — just know that IES is compatible with it.

---

## Trust & Security Terms

### SHA-256 Content Hash
**What:** A mathematical fingerprint of a file. If you change even ONE character in the file, the hash completely changes.
**How we use it:**
  1. Registry publishes policy pack with hash: `af0e09...`
  2. We download the policy pack
  3. We compute the hash ourselves
  4. If our hash matches `af0e09...` → data is authentic
  5. If it doesn't match → someone tampered with it, reject
**Analogy:** Like a sealed medicine box. If the seal is intact, you trust the medicine. If the seal is broken, you don't.

### Verifiable Credential (VC)
**What:** A tamper-proof digital certificate signed with cryptography.
**Structure:** Issuer (who issued it) + Subject (who it's about) + Claims (what it says) + Proof (cryptographic signature).
**Example:** BESCOM issues a VC saying "Priya Sharma is our consumer, meter #789456, connected since 2020."
**For us:** We may need to present a credential proving we're a legitimate technology provider when requesting data from the registry.

### DID (Decentralized Identifier)
**What:** A unique ID for an entity that doesn't depend on any central authority.
**Format:** `did:web:bescom.karnataka.gov.in`
**For us:** Every entity in DeDi has a DID. Ours will be something like `did:web:renewalytics.in`.

### Ed25519 Signature
**What:** A type of cryptographic digital signature. Fast, secure, small.
**For us:** ONIX signs our messages with Ed25519 automatically. We don't implement this ourselves.

---

## Infrastructure Terms

### Docker / Docker Compose
**What:** Software that runs applications in isolated containers. Like mini virtual machines but lightweight.
**For us:** ONIX and the devkit run as Docker containers. We start them with `docker compose up`.
**You need:** Docker Desktop installed and running (the whale icon in your menu bar).

### Devkit (IES Energy Devkit)
**What:** A package from IES containing Docker containers for mock services + sample data + Postman collections.
**What it contains (expected):**
  - Mock Policy Registry (has tariff policy packs for us to fetch)
  - Mock SERC (for regulatory data exchange teams)
  - Mock AMISP (for meter data exchange teams)
  - BAP adapter configuration (pre-configured ONIX for IES)
  - Sample data and test vectors
**For us:** `git clone <devkit-url> && docker compose up` → instant sandbox with everything running.

### Conformance Kit
**What:** An official test suite that IES runs against your implementation on Day 2.
**What it checks:**
  1. Envelope structure (is your JSON formatted correctly?)
  2. Schema validity (does it pass IES_Program schema validation?)
  3. Credential handling (did you verify signatures?)
  4. payloadHash verification (did you check SHA-256?)
  5. Test vector matching (does your engine produce correct outputs?)
**For us:** We run this at 12:00 on Day 2. Our engine must pass all checks.

### Execution Trace
**What:** A step-by-step log of how the billing engine computed the bill.
**What it shows per interval:**
  - Timestamp and kWh consumed
  - Which slab was applied and at what rate
  - Which ToU slot was applied and what adjustment
  - Which clause in the tariff order this rule comes from
  - The computed charge for this interval
**For us:** This is a new feature we need to add to tariff_engine.py. The judges want to see transparency — not just the final bill, but HOW it was computed.

### Cross-Team Interop
**What:** On Day 2 afternoon, two TI teams download the SAME policy pack and run their engines independently. If both produce identical bills → the specification works.
**For us:** Our engine is already deterministic (same input = same output). This is where our test vectors and hash verification shine.

---

## Quick Reference Table

| Term | One-line meaning | Do we build it? |
|---|---|---|
| **IES** | Rules for energy data exchange | No — we follow the rules |
| **Beckn** | Standard request-response protocol | No — ONIX handles it |
| **ONIX** | Middleware that speaks Beckn for us | No — we run it as Docker |
| **DeDi** | Phone book for energy entities | No — we register on it |
| **DDM** | Data marketplace spec on Beckn | No — the registry uses it |
| **Policy Pack** | Tariff order as JSON | We CONSUME it (fetch + execute) |
| **IES_Program** | Schema for policy packs | We VALIDATE against it |
| **IES_Report** | Schema for meter data | We READ it as billing input |
| **Tariff Engine** | Parses policy pack, computes bill | **YES — this is what we build** |
| **Test Vectors** | Input/output pairs proving correctness | **YES — we run these** |
| **Execution Trace** | Step-by-step billing log | **YES — we produce this** |
| **SHA-256 Hash** | Fingerprint for tamper detection | **YES — we compute and verify** |
| **Conformance Kit** | Official test suite | No — IES provides, we pass it |
| **Docker** | Runs ONIX and devkit containers | No — we just start it |

---

*Created for IES Bootcamp April 15-17, 2026 | Renewalytics Team*
