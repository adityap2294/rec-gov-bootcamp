# IES Bootcamp — Updated Plan After Official Email

## What Changed From Our Original Assumptions

The official bootcamp plan reveals **critical new details** that change our approach:

| What we assumed | What's actually happening |
|---|---|
| Just build a standalone tariff engine | Must work through **Beckn ONIX** network — DeDi discovery, signed messages |
| No infrastructure needed | Must run **Beckn ONIX locally** via Docker before arriving |
| DeDi publishing is optional nice-to-have | DeDi registration is **mandatory Day 1 morning** |
| We choose what to build freely | There's a **specific sequence**: DeDi lookup → fetch catalog → download Policy Pack → verify hash → run engine → pass test vectors |
| Dev kit is vague | Dev kit is a **Docker-based kit** shipping tomorrow with mock services |
| Our tariff engine is the whole demo | Our engine is **one piece** — must also do DeDi discovery, hash verification, conformance tests, and cross-team interop |

**Good news:** Our tariff engine (`tariff_engine.py`) is still the core. It just needs to be plugged into the Beckn/DeDi infrastructure.

---

## The Official Day-by-Day Plan (Simplified)

### Day 1 — April 15 (Setup + Core Build)

**Morning 09:00–13:00: Architecture + Sandbox**

| Time | What happens | What YOU do |
|---|---|---|
| 09:00-09:45 | Architecture walkthrough by IES team | Listen, take notes |
| 09:45-13:00 | Hands-on setup | Follow steps below |

**Hands-on setup steps (09:45-13:00):**

```
Step 1: Clone devkit + start ONIX
   git clone <ies-energy-devkit>       ← URL will come with devkit tomorrow
   docker compose up                   ← Starts your BAP adapter + services
   Verify BAP adapter is healthy

Step 2: DeDi verification
   Call DeDi lookup with your subscriber_id
   Verify: your subscriber_url and signing_public_key are returned
   Also lookup: mock-serc, mock-amisp, mock-policy-registry
   (these are mock services the IES team runs for everyone)

Step 3: First API call through ONIX
   FOR TARIFF INTELLIGENCE (our use case):
   → DeDi lookup to find mock-policy-registry
   → Fetch catalog from it
   → Download a Policy Pack from the catalog
   → Verify its SHA-256 hash
```

**Target by 13:00:** Adapter running, DeDi discovery working, first Policy Pack downloaded.

**Afternoon 13:00–17:00: Core Build (Our Use Case = TI)**

This is where `tariff_engine.py` comes in:

```
AM portion (after lunch):
   1. DeDi lookup → find mock Policy Registry endpoint
   2. Fetch catalog from mock Policy Registry
   3. Download EffectivePolicyObject (the Policy Pack)
   4. Verify content hash (SHA-256)
   5. Parse TariffPlan (slabs, demand charges, surcharges)
   6. Parse ToDOverlay (Time-of-Day adjustments)
   7. Parse test vectors (provided WITH the Policy Pack)

PM portion:
   1. Implement tariff engine (WE ALREADY HAVE THIS)
   2. Run against test data
   3. Debug mismatches
   4. Produce execution trace showing clause/slab applied at each step

EOD Target: Policy Pack hash-verified, majority of test vectors passing,
            execution trace produced.
```

### Day 2 — April 16 (Complete + Integrate)

**Morning 09:00–12:00: Complete End-to-End**
- All test vectors passing
- Clause-level execution trace working
- Every step produces audit trail

**12:00–13:00: Conformance Test Run**
- Run the **official conformance kit** (they provide this)
- Tests: envelope structure, schema validity, credential handling, payloadHash verification, test vector matching
- Results shared with all teams

**14:00–17:00: Cross-Team Integration**
- **Key moment:** Two teams run the SAME Policy Pack through their billing engines
- If both produce **identical outputs** → deterministic execution is proved
- Cross-use-case: Combine EDX telemetry + TI tariff → annotated telemetry with pricing

### Day 3 — April 17 (Demo + Feedback)
- 10-15 min per team
- End-to-end demo
- Conformance results
- Cross-team interop demo
- What was hard + 3+ actionable spec feedback items

---

## New Terms From the Plan — Explained

### EffectivePolicyObject
This is what IES calls the **complete Policy Pack**. It's not just the tariff slabs — it includes:
- `TariffPlan` — slabs, demand charges, surcharges (what we already parse)
- `ToDOverlay` — Time-of-Day adjustments (what we already handle as TOU_SLOT)
- `Test vectors` — input/output pairs that come WITH the policy pack (we create our own, but theirs are the official ones we must match)
- `Clause traceability` — each slab/rule maps back to the original tariff order paragraph

### Execution Trace
Not just the final bill — a **step-by-step log** showing:
```
Interval 1: 3.1 kWh at 08:30 (morning peak)
  → Slab: 0-200 @ Rs 3.00/kWh → base = Rs 9.30
  → ToU: morning peak +20% → adjusted = Rs 11.16
  → Clause: DERC Order 2024, Section 4.2.1, Slab 1

Interval 2: 4.2 kWh at 12:00 (normal hours)
  → Slab: 0-200 @ Rs 3.00/kWh → base = Rs 12.60
  → ToU: none → adjusted = Rs 12.60
  → Clause: DERC Order 2024, Section 4.2.1, Slab 1
```

This is what the judges want to see — full transparency of how the bill was computed.

### BAP Adapter
**BAP = Buyer Application Platform.** In Beckn protocol, the "buyer" is the one requesting data. For us:
- We are the BAP (we request tariff data)
- The mock-policy-registry is the BPP (it provides tariff data)
- ONIX is the middleware that handles signing, routing, and message formatting

We don't build the BAP adapter — ONIX does it. We talk TO ONIX via simple HTTP calls.

### Conformance Kit
A test suite that IES runs against your implementation. It checks:
1. Envelope structure (correct JSON-LD, correct fields)
2. Schema validity (validates against IES_Program schema)
3. Credential handling (did you verify the signer?)
4. payloadHash verification (did you check SHA-256?)
5. Test vector matching (did your engine produce correct outputs?)

---

## What You Must Do BEFORE April 15

### Task 1: Register on DeDi (DO THIS NOW)

Go to: **https://publish.dedi.global/**

Register Renewalytics:
- Organization name: Renewalytics
- Subscriber ID: something like `renewalytics.in` or what they assign
- You'll get back a namespace

This is a web form. Shubham can help with this.

### Task 2: Install Docker Desktop (if not already)

```bash
# Check if Docker is installed
docker --version
docker compose version

# If not installed, download from https://www.docker.com/products/docker-desktop/
# Make sure Docker Desktop is RUNNING (the whale icon in menu bar)
```

### Task 3: Clone Beckn ONIX and Test Locally

```bash
cd /Users/aditya/Renewalytics/Ies-bootcamp

# Clone Beckn ONIX
git clone https://github.com/beckn/beckn-onix.git

# Try the quick setup
cd beckn-onix/install
chmod +x setup.sh
./setup.sh
```

This should start Redis + ONIX adapter. If it works, you're ahead of most teams.

### Task 4: Clone DDM Repo

```bash
cd /Users/aditya/Renewalytics/Ies-bootcamp
git clone https://github.com/beckn/DDM.git
```

### Task 5: Wait for Devkit (coming tomorrow)

The IES team said: *"A dedicated Devkit with use-case-specific implementations will be shared tomorrow."*

This will likely be:
- A Docker compose file with mock services (mock-serc, mock-amisp, mock-policy-registry)
- Postman/Bruno collections
- Sample Policy Packs with official test vectors
- BAP adapter configuration for IES

**When it arrives, clone it immediately and run `docker compose up`.**

---

## What Needs to Change in Our Engine

Our `tariff_engine.py` is solid for the CORE billing logic. But the bootcamp expects a few more things:

### 1. Fetch Policy Pack from DeDi (instead of hardcoded tariff data)

```
BEFORE (what we have):
  Hardcoded DELHI_DOMESTIC_TARIFF dict → parse → Policy Pack

AFTER (what bootcamp expects):
  DeDi lookup → find mock-policy-registry URL
  → HTTP GET catalog from that URL
  → Download EffectivePolicyObject (Policy Pack JSON)
  → Verify SHA-256 hash
  → Parse into our billing engine
```

### 2. Execution Trace (new feature needed)

Each billing step must produce a trace entry:
```json
{
  "interval_id": 3,
  "timestamp": "2026-04-01T07:00:00Z",
  "kwh": 2.5,
  "slab_applied": "0-200:3.00",
  "slab_clause": "Section 4.2.1",
  "base_charge": 7.50,
  "tou_slot": "06:00:00-10:00:00 SURCHARGE 20%",
  "tou_adjusted_charge": 9.00,
  "data_quality": "VALID"
}
```

### 3. Handle Official Test Vectors (not just our own)

The Policy Pack from mock-policy-registry will come WITH test vectors. Our engine must:
- Read those test vectors
- Run each one
- Produce matching outputs
- Report pass/fail

### 4. Cross-Team Interop Readiness

On Day 2 afternoon, another team will run the SAME Policy Pack through THEIR engine. Both must produce identical results. This is why determinism matters — and we already have it.

---

## Updated Architecture

```
                    ┌──────────────┐
                    │   DeDi       │
                    │  (Registry)  │
                    └──────┬───────┘
                           │ lookup: "where is the policy registry?"
                           ▼
                    ┌──────────────┐
                    │  Beckn ONIX  │
                    │  (Our BAP    │
                    │   Adapter)   │
                    └──────┬───────┘
                           │ HTTP request via Beckn protocol
                           ▼
                    ┌──────────────────────┐
                    │  Mock Policy Registry │
                    │  (BPP — IES runs it) │
                    └──────┬───────────────┘
                           │ returns: catalog with Policy Pack URLs
                           ▼
                    ┌──────────────────────┐
                    │  Download Policy Pack │
                    │  (EffectivePolicyObj) │
                    │  + Verify SHA-256     │
                    └──────┬───────────────┘
                           │
                           ▼
            ┌──────────────────────────────┐
            │   OUR TARIFF ENGINE          │
            │   (tariff_engine.py)         │
            │                              │
            │   Parse slabs + ToD          │
            │   Compute bill               │
            │   Run test vectors           │
            │   Produce execution trace    │
            │   Pass conformance kit       │
            └──────────────────────────────┘
```

---

## Revised Checklist

### Before April 15 (Do NOW)
- [ ] Register on DeDi: https://publish.dedi.global/
- [ ] Install Docker Desktop and verify: `docker --version`
- [ ] Clone Beckn ONIX: `git clone https://github.com/beckn/beckn-onix.git`
- [ ] Clone DDM: `git clone https://github.com/beckn/DDM.git`
- [ ] Test ONIX locally: `cd beckn-onix/install && ./setup.sh`
- [ ] When devkit arrives tomorrow: clone + `docker compose up` immediately

### Day 1 Morning (09:00-13:00)
- [ ] Follow architecture walkthrough
- [ ] Start devkit Docker containers
- [ ] Verify DeDi registration
- [ ] DeDi lookup for mock-policy-registry
- [ ] First API call: fetch catalog via ONIX
- [ ] Download Policy Pack + verify hash

### Day 1 Afternoon (13:00-17:00)
- [ ] Parse EffectivePolicyObject (TariffPlan + ToDOverlay)
- [ ] Run tariff engine against official test data
- [ ] Add execution trace to billing output
- [ ] Debug mismatches against official test vectors
- [ ] EOD: hash verified, most test vectors passing, trace produced

### Day 2 Morning (09:00-12:00)
- [ ] All test vectors passing
- [ ] Complete execution trace with clause traceability
- [ ] Full end-to-end: DeDi → fetch → verify → compute → trace

### Day 2 Midday (12:00-13:00)
- [ ] Run conformance kit
- [ ] Fix any failures

### Day 2 Afternoon (14:00-17:00)
- [ ] Cross-team interop: same Policy Pack, two engines, identical output
- [ ] Cross-UC: combine meter data (EDX) + our tariff → annotated pricing

### Day 3 (10-15 min demo)
- [ ] End-to-end demo
- [ ] Show conformance results
- [ ] Show cross-team interop
- [ ] Present 3+ spec feedback items

---

*Updated after official bootcamp email — April 13, 2026 | Renewalytics Team*
