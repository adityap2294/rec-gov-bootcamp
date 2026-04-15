# IES Data Exchange Devkit - Complete Walkthrough

Everything you need to understand before Day 1 (April 15).

---

## What Is The Devkit?

The devkit is a **ready-made local testnet** that simulates a complete Beckn energy data exchange. It gives you:

1. **Docker containers** that run the Beckn network locally on your laptop
2. **30 sample JSON messages** (15 per use case) showing every step of a data exchange
3. **A test script** that fires all 30 messages and verifies they work

Think of it as: "here's a working energy data exchange, run it and see what happens."

---

## The 5 Docker Services

When you run `docker compose -f docker-compose-adapter.yml up -d`, you get:

| Service | Port | What It Does |
|---------|------|-------------|
| **redis** | 6379 | Cache for ONIX adapters (stores temp data during message flow) |
| **onix-bap** | 8081 | ONIX adapter acting as **BAP** (the data requester/consumer side) |
| **onix-bpp** | 8082 | ONIX adapter acting as **BPP** (the data provider side) |
| **sandbox-bap** | 3001 | Mock BAP application — pretends to be BESCOM's backend requesting data |
| **sandbox-bpp** | 3002 | Mock BPP application — pretends to be IntelliGrid's backend serving data |

### How messages flow:

```
Your curl command
    → onix-bap (8081)     ← signs the message, validates schema
        → onix-bpp (8082) ← verifies signature, validates schema
            → sandbox-bpp (3002) ← mock provider app, returns ACK

And for responses:
sandbox-bpp → onix-bpp (signs) → onix-bap (verifies) → sandbox-bap (3001)
```

**Key insight**: ONIX is the middleware. It handles all the Beckn protocol stuff (signing, validation, routing). The sandboxes are dummy apps that just return ACK to everything. In the real bootcamp, **your tariff engine replaces the sandbox**.

---

## The 2 Use Cases

### Use Case 1: AMI Meter Data Exchange (AMISP → DISCOM)
- **Who**: IntelliGrid (AMI service provider) sends meter data to BESCOM (discom)
- **What data**: `IES_Report` — 15-minute kWh smart meter readings
- **Real scenario**: BESCOM contracted IntelliGrid to install smart meters. IntelliGrid reads meters every 15 min and sends data to BESCOM for billing.

### Use Case 2: ARR Filing (DISCOM → Regulator)
- **Who**: BESCOM (discom) sends revenue filing to APERC (regulator)
- **What data**: `IES_ARR_Filing` — cost breakdowns (power purchase, O&M, depreciation, etc.) with fiscal year line items
- **Real scenario**: Every year, BESCOM submits its Aggregate Revenue Requirement to the regulator for tariff approval.

Both use cases follow the **exact same 15-step Beckn flow** — only the data payload changes.

---

## The 15-Step Beckn Flow (Explained With Real Data)

Using Use Case 1 (meter data) as the example:

### Phase 1: Catalog (BPP publishes what it has)

**Step 1: `publish-catalog.json`** — BPP → catalog service
```
IntelliGrid says: "I have AMI meter data for Bengaluru Zone A, Q1 2026.
It's 15-min interval readings. Delivery method: INLINE (embedded in message).
Price: ₹0 (covered under existing BESCOM-AMISP contract)."
```

**Step 2: `subscribe-catalog.json`** — BAP subscribes for catalog updates

**Step 3: `discover-request.json`** — BAP searches the catalog
```
BESCOM says: "Show me all active datasets" 
(uses JSONPath filter: $.catalogs[*].resources[*] ? (@.isActive == true))
```

### Phase 2: Negotiation (BAP picks what it wants)

**Step 4: `select-request.json`** — BAP picks a dataset + offer
```
BESCOM says: "I want the AMI meter data, delivered inline"
```

**Step 5: `on-select-response.json`** — BPP responds with terms
```
IntelliGrid says: "OK, here's the draft contract. 
Resource: AMI Meter Data Bengaluru Zone A Q1 2026
Access method: INLINE
Price: ₹0 (existing contract BESCOM-AMISP-2025-001)
Status: DRAFT"
```

**Step 6: `init-request.json`** — BAP provides details to proceed

**Step 7: `on-init-response.json`** — BPP confirms ready

### Phase 3: Contract (BAP confirms the deal)

**Step 8: `confirm-request.json`** — BAP confirms
```
BESCOM says: "Confirm this order. Contract status: ACTIVE. Payment: COMPLETED."
```
Notice: status changed from `DRAFT` → `ACTIVE`, settlement added showing payment complete.

**Step 9: `on-confirm-response.json`** — BPP acknowledges active contract

### Phase 4: Delivery (The actual data exchange)

**Step 10: `status-request.json`** — BAP asks "where's my data?"

**Step 11: `on-status-response-processing.json`** — BPP says "still preparing"

**Step 12: `on-status-response-ready-url.json`** — Delivery Mode A: URL download
```
IntelliGrid says: "Here's a download link + SHA-256 checksum"
```

**Step 13: `on-status-response-ready-inline.json`** — Delivery Mode B: INLINE (the important one!)
```
IntelliGrid says: "Here's the actual data embedded in the message"
```

This is where `dataPayload` carries the real energy data:
```json
"dataPayload": {
  "@type": "IES_Report",
  "reportName": "AMI_15min_usage_BLR_ZoneA_20260401",
  "resources": [{
    "resourceName": "METER-BESCOM-SM-2025-654321",
    "intervals": [
      { "start": "00:00", "duration": "PT15M", "values": [0.42] },  ← 0.42 kWh
      { "start": "00:15", "duration": "PT15M", "values": [0.38] },  ← 0.38 kWh
      { "start": "00:30", "duration": "PT15M", "values": [0.35] },
      { "start": "00:45", "duration": "PT15M", "values": [0.31] }
    ]
  }]
}
```

### Phase 5: Cancellation

**Step 14: `cancel-request.json`** — BAP cancels
**Step 15: `on-cancel-response.json`** — BPP acknowledges cancellation

---

## Use Case 2: What's Different?

Same 15 steps, but the `dataPayload` in step 13 carries `IES_ARR_Filing` instead:

```json
"dataPayload": {
  "objectType": "ARR_FILING",
  "filingId": "KERC/ARR/BESCOM/2025-26",
  "licensee": "BESCOM",
  "regulatoryCommission": "KERC",
  "currency": "INR",
  "unitScale": "CRORE",
  "fiscalYears": [{
    "fiscalYear": "FY 2025-26",
    "lineItems": [
      { "head": "Power Purchase Cost",  "amount": 18245.50 },
      { "head": "Transmission Cost",    "amount": 2150.00 },
      { "head": "O&M Expenses",         "amount": 3420.75 },
      { "head": "Depreciation",         "amount": 1890.30 },
      { "head": "Interest on Loan",     "amount": 1245.00 },
      { "head": "Return on Equity",     "amount": 980.25 },
      { "head": "Non-Tariff Income",    "amount": -450.00 },
      { "head": "Total ARR",            "amount": 27481.80 }
    ]
  }]
}
```

That's BESCOM telling the regulator: "we need ₹27,481.80 crore next year."

---

## The Config Files

### `config/local-simple-bap.yaml` (BAP adapter config)
- Port: 8081
- Identity: `bap.example.com`
- Uses `dediregistry` plugin (talks to DeDi at `fabric.nfh.global`)
- Has signing keys for BAP
- Schema validation via Beckn v2.0.0 spec (fetched from GitHub)
- Two modules:
  - `bapTxnReceiver` (/bap/receiver/) — receives responses from BPP, validates signature + schema
  - `bapTxnCaller` (/bap/caller/) — sends requests to BPP, signs them + validates schema

### `config/local-simple-bpp.yaml` — same structure, different keys, port 8082

### Routing configs — tell ONIX where to forward messages:
- BAP Caller → forwards to BPP receiver
- BPP Receiver → forwards to sandbox-bpp (the mock app)
- BPP Caller → forwards to BAP receiver
- BAP Receiver → forwards to sandbox-bap (the mock app)

---

## The Test Script (`scripts/test-workflow.sh`)

Dead simple — it does this:
1. Health check BAP (8081) and BPP (8082)
2. Fires each JSON file as a curl POST to the right endpoint
3. Checks the response is HTTP 200 with `"status": "ACK"`
4. Reports pass/fail

Run it:
```bash
cd DEG/devkits/data-exchange
./scripts/test-workflow.sh all        # both use cases (30 steps)
./scripts/test-workflow.sh usecase1   # just meter data (15 steps)
./scripts/test-workflow.sh usecase2   # just ARR filing (15 steps)
```

---

## How This Relates To Your Tariff Engine

The devkit shows data exchange for meter data and ARR filings. Your tariff engine use case would follow the **exact same 15-step pattern**, but:

| Devkit UC1 | Your Use Case |
|------------|---------------|
| IntelliGrid (AMISP) = BPP | Your mock-policy-registry = BPP |
| BESCOM = BAP | Your tariff consumer = BAP |
| `IES_Report` in dataPayload | `IES_Program` (policy pack) in dataPayload |
| Meter readings (kWh) | Tariff slabs, TOU rates, policy rules |

So the devkit is your template. You just swap the `dataPayload` content from meter data to tariff policy packs.

---

## Quick Commands Cheat Sheet

```bash
# Start everything
cd DEG/devkits/data-exchange/install
docker compose -f docker-compose-adapter.yml up -d

# Check health
curl http://localhost:8081/health
curl http://localhost:8082/health
curl http://localhost:3001/api/health
curl http://localhost:3002/api/health

# Run tests
cd ..
./scripts/test-workflow.sh all

# View logs
cd install
docker compose -f docker-compose-adapter.yml logs -f onix-bap
docker compose -f docker-compose-adapter.yml logs -f onix-bpp

# Stop everything
docker compose -f docker-compose-adapter.yml down
```

---

## Key Takeaways Before Tomorrow

1. **The devkit is a working example** — you don't need to build the network layer, ONIX handles it
2. **Every Beckn exchange follows the same 15 steps** — publish, discover, select, init, confirm, status, cancel
3. **The actual energy data lives in `dataPayload`** — everything else is Beckn protocol boilerplate
4. **INLINE delivery embeds data in the message** — no external URLs needed
5. **Your job at the bootcamp**: replace the sandbox-bpp with your actual tariff engine that serves `IES_Program` policy packs instead of `IES_Report` meter data
6. **The test script verifies everything works** — modify the JSON examples for your use case and run the test script to validate
