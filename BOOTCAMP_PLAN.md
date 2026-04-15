# IES Bootcamp Plan — Renewalytics

## Team
- **Aditya Patil** — Developer (sole coder)
- **Shubham Gote** — Domain Expert

## Chosen Use Case: Machine Readable Policies (Tariff as Code)

### Why This Use Case
- Schemas already exist and are well-defined
- No complex auth/consent flows needed (public data exchange)
- Clear deliverable: tariff order → JSON policy pack → deterministic billing
- Domain expert handles tariff interpretation, developer codes
- Example files already provided in the repo

### What We Build (Day 1–2)

1. **Tariff Parser** — Takes a tariff order and maps it to IES `PROGRAM` schema with `SLAB_DEFINITION`, `TOU_SLOT`, `TOU_CAPABILITIES` attributes
2. **Billing Engine** — Takes a policy pack + meter readings → computes bill deterministically
3. **Test Vectors** — Input/output pairs proving identical results across systems
4. **Public Publishing** — Register policy pack in DeDi directory with content hash and schema reference

### Day 3: Demo
End-to-end: tariff order in → policy pack out → billing engine → deterministic results → published to directory → discoverable by other teams

### Key Schemas
- `IES_Program` — tariff/policy container (extends OpenADR 3.0)
- `IES_Attribute` — flexible key-value for slab defs, ToU slots
- `TOU_Adjustment` — time slot + surcharge/discount
- `IES_Report` — for meter data/telemetry

### IES-Provided Infrastructure
- JSON Schemas (complete set)
- Credential Services (W3C Verifiable Credentials)
- DeDi Directory Instance
- BECKN Gateways
- Sample/Synthetic Data
- Postman/Bruno API Collections

### Scalability Talking Points
- Policy packs are static, cacheable JSON — CDN-friendly
- Billing engine is stateless, pure function — horizontally scalable
- JSON-LD enables federation without shared databases
- Content hashes enable offline verification
- Schema extensibility via OpenADR 3.0 attribute pattern
