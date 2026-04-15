# Energy Credentials - India Examples

> **Note:** This is not the final version. These schemas will evolve as we uncover more use cases.
> **Disclaimer:** All names, consumer numbers, addresses, and other identifying information used in these examples are for illustrative purposes only. References to real organizations are used solely to demonstrate realistic credential structures and do not imply any partnership, endorsement, or affiliation with the India Energy Stack (IES) initiative. These examples are meant to help implementers understand the credential format and should be adapted to reflect actual issuer details and regulatory requirements during production use.

This folder contains India-specific examples of verifiable credentials for the energy sector, based on the [Beckn DEG Energy Credentials Specification](https://github.com/beckn/DEG/tree/main/specification/energy-credentials).

---

## Credential Categories

### 1. Utility Customer Credential

**Purpose:** Establishes the basic identity of a utility customer. This is the foundational credential that links a person to their electricity connection.

**What it contains:**
- Consumer number
- ID number (masked for privacy)
- Customer name
- Installation address
- Meter number
- Service connection date

**Who issues it:** The DISCOM (Distribution Company) where the customer has a connection.

**Example:** [utility-customer-vc.json](examples/utility-customer-vc.json)

---

### 2. Customer Role Credentials

These credentials describe the different roles a customer can assume in the energy ecosystem. This section is **not exhaustive** and will evolve.

#### 2a. Consumption Profile Credential

**Purpose:** Describes the customer's electricity consumption characteristics - their load profile, connection type, and tariff category.

**What it contains:**
- Premises type (residential, commercial, industrial)
- Connection type (single-phase, three-phase)
- Sanctioned load in kW
- Tariff category code

**Use cases:** Tariff determination, load forecasting, eligibility for demand response programs.

**Example:** [consumption-profile-vc.json](examples/consumption-profile-vc.json)

---

#### 2b. Generation Profile Credential

**Purpose:** Describes a customer's distributed energy resource (DER) - typically a rooftop solar installation. This credential turns a consumer into a "prosumer".

**What it contains:**
- Generation asset ID
- Type (Solar, Wind, etc.)
- Installed capacity in kW
- Commissioning date
- Equipment details (manufacturer, model)

**Use cases:** Net metering settlement, renewable energy certificate (REC) issuance, grid injection tracking.

**Example:** [generation-profile-vc.json](examples/generation-profile-vc.json)

---

#### 2c. Storage Profile Credential

**Purpose:** Describes a customer's battery energy storage system (BESS). Enables participation in virtual power plants and grid balancing.

**What it contains:**
- Storage asset ID
- Storage capacity in kWh
- Power rating in kW
- Storage type (Lithium-ion, Lead-acid, etc.)
- Commissioning date

**Use cases:** Virtual power plant aggregation, peak shaving, frequency regulation services.

**Example:** [storage-profile-vc.json](examples/storage-profile-vc.json)

---

### 3. Program Enrollment Credential

**Purpose:** Records a customer's enrollment in specific utility programs. This proves participation eligibility without revealing unnecessary personal details.

**What it contains:**
- Program name and code
- Enrollment date

**India-relevant programs:**
- Time-of-Day (ToD) tariff programs
- Demand Response programs
- Green energy / renewable purchase programs
- Peer-to-peer energy trading pilots
- PM-KUSUM scheme enrollment

**Example:** [program-enrollment-vc.json](examples/program-enrollment-vc.json)

---

### 4. Meter Data Credential

**Purpose:** Captures historical interval meter readings for a single meter. This credential enables tamper-evident custody of time-series data aligned with Green Button (ESPI/NAESB) semantics.

**What it contains:**
- Consumer and meter identification
- Reading type (commodity, flow direction, unit of measure, interval length)
- Coverage period (date range of data)
- Interval blocks with 15-minute readings (value and optional cost per interval)
- Quality of reading indicators

**Who issues it:** The DISCOM that owns the metering infrastructure.

**Use cases:** Single-meter demand forecasting for P2P trading, verifiable consumption history for energy programs, portable meter data across utility boundaries.

**India-relevant context:**
- Smart meter AMI rollout under the RDSS scheme provides the 15-minute interval data
- Useful for KERC-approved P2P trading pilots and demand response participation
- Time zone set to Asia/Kolkata (IST), costs in INR

**Example:** [meter-data-vc.json](examples/meter-data-vc.json)

---

### 5. Billing Summary Credential

**Purpose:** Captures aggregated billing period data with costs and consumption totals, aligned with Green Button UsageSummary semantics. This complements the Meter Data Credential — where meter data provides granular 15-minute readings, the billing summary provides monthly cost and consumption totals.

**What it contains:**
- Consumer and meter identification
- Coverage period (date range)
- Billing periods with:
  - Total bill amount
  - Total consumption (value, unit, scale)
  - Additional costs (surcharges, penalties)
  - Quality of reading
  - Optional line item breakdown (generation charges, wheeling charges, taxes, credits)

**Who issues it:** The DISCOM that bills the customer.

**Use cases:** Creditworthiness assessment for energy programs, historical spend analysis, program eligibility verification, energy cost benchmarking.

**India-relevant context:**
- Line items reflect Indian tariff structure: slab-based energy charges, wheeling/transmission, electricity duty, KERC regulatory surcharge
- Net metering (SRTPV) solar export credits appear as `energyGenerationCredit` line items
- Late payment surcharges appear as `administrativeFee`
- Currency in INR, time zone Asia/Kolkata

**Example:** [billing-summary-vc.json](examples/billing-summary-vc.json)

---

## Reference

For the canonical specification (schemas, JSON-LD contexts), see:
- [Beckn DEG Energy Credentials](https://github.com/beckn/DEG/tree/main/specification/energy-credentials)
  - [Meter Data VC — Schema, Context, Vocab](https://github.com/beckn/DEG/tree/main/specification/energy-credentials/meter-data-vc)
  - [Billing Summary VC — Schema, Context, Vocab](https://github.com/beckn/DEG/tree/main/specification/energy-credentials/billing-summary-vc)
