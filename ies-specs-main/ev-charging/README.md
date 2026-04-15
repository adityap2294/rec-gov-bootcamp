# EV Charging - Version 0.1

**Status:** Part of IES 0.1 milestone

## Overview

IES adopts the Digital Energy Grid (DEG) EV Charging specification for version 0.1. This specification defines the protocol and semantics for electric vehicle charging transactions on the Beckn Protocol.

## EV Charging Schema

The EV Charging specification defines how electric vehicle charging services are represented and transacted using the Beckn Protocol. The schema maps EV charging domain concepts to Beckn Protocol primitives.

### Schema Structure

The EV Charging schema is an application-specific composition of Beckn Protocol primitives:

- **Category Codes**: Standardized codes for charging station types, connector types, and service categories
- **Extended Attributes**: Additional fields in `Item`, `Fulfillment`, and `Order` objects for EV-specific metadata

### Key Schema Components

1. **Discovery Schema**: Supports geographic discovery (circular boundaries, route-based), connector type filtering, availability time-range queries, and CPO-specific searches
2. **Order Schema**: Handles both immediate (walk-in) and scheduled (reservation) charging orders with time-based fulfillment windows
3. **Fulfillment Schema**: Tracks charging session lifecycle including start time, energy delivered, duration, and real-time status updates
4. **Payment Schema**: Supports multiple pricing models (per kWh, per minute, hybrid) and payment methods

### Schema References

| Schema Type | Description | Schema Definition Link |
|-------------|-------------|----------------------|
| **EvChargingService** | Defines the structure and attributes of electric vehicle charging service offerings | [EvChargingService Schema](https://github.com/beckn/protocol-specifications-new/tree/draft/schema/EvChargingService/v1) |
| **EvChargingSession** | Outlines charging session details including start/end times, energy consumed, and costs | [EvChargingSession Schema](https://github.com/beckn/protocol-specifications-new/tree/draft/schema/EvChargingSession/v1) |
| **EvChargingOffer** | Defines charging service offers including pricing, availability, and terms | [EvChargingOffer Schema](https://github.com/beckn/protocol-specifications-new/tree/draft/schema/EvChargingOffer/v1) |

#### Additional Resources

- **Implementation Guide**: [EV Charging Implementation Guide](https://github.com/India-Energy-Stack/ies-docs/blob/main/implementation-guides/EV-Charging/EV_Charging_Implementation_Guide.md) - Complete API workflows, examples, and integration guidance

### Semantic Model

The EV Charging semantic model maps domain-specific concepts to Beckn Protocol structures as shown in the table below:

| EV Charging Concept | Beckn Protocol Primitive | Description |
|---------------------|--------------------------|-------------|
| **Charging Station** | `Provider` | Represents a charging location or facility operated by a Charge Point Operator (CPO) |
| **EVSE (Electric Vehicle Supply Equipment)** | `Item` | Individual charging point/connector with specific attributes (power rating, connector type, availability) |
| **Connector Type** | `EvChargingService.ConnectorType` | Standardized connector standards (CCS2, CHAdeMO, Type 2, GB/T, etc.) defined in EvChargingService/v1 attributes.yaml |
| **Charging Session** | `Fulfillment` | Active charging operation tracking energy delivery, duration, and status |
| **Reservation** | `Order` with time-based `Fulfillment` | Scheduled charging slot booking with start/end time windows |
| **Pricing Model** | `Quote` / `Payment` | Supports time-based (per minute), energy-based (per kWh), or hybrid pricing models |
| **Location** | `Location` | GPS coordinates, address, and accessibility information for charging stations |
| **Energy Delivered** | `Fulfillment.tracking` | Energy consumption metrics (kWh) tracked during charging session |
| **CPO (Charge Point Operator)** | `Provider` | Organization that operates and manages charging infrastructure |
| **Charging Tariff** | `PriceSpecification` | Pricing breakdown including base rate, taxes, and applicable discounts defined in core.yaml PriceSpecification component |

