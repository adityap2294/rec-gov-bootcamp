# Energy Peer-to-Peer Trading - Version 0.1

**Status:** Part of IES 0.1 milestone

## Overview

IES adopts the Digital Energy Grid (DEG) Energy Peer-to-Peer Trading specification for version 0.1. This specification defines the protocol and semantics for peer-to-peer energy trading transactions on the Beckn Protocol.

## Energy Peer-to-Peer Trading Schema

The Energy Peer-to-Peer Trading specification defines how energy resources, trade contracts, deliveries, and offers are represented and transacted using the Beckn Protocol. The schema maps energy trading domain concepts to Beckn Protocol primitives.

### Schema Structure

The Energy Peer-to-Peer Trading schema is an application-specific composition of Beckn Protocol primitives:

- **Category Codes**: Standardized codes for energy resource types, trade contract types, and service categories
- **Extended Attributes**: Additional fields in `Item`, `Fulfillment`, and `Order` objects for energy trading-specific metadata

### Key Schema Components

1. **Discovery Schema**: Supports discovery of energy resources, available energy offers, and trading opportunities based on energy type, quantity, price range, time-based availability, energy source certification, contract terms, and producer ratings
2. **Contract Schema**: Handles energy trade contract creation, negotiation, and agreement between energy producers and consumers
3. **Delivery Schema**: Tracks energy delivery lifecycle including scheduled delivery windows, actual delivery, and metering data
4. **Payment Schema**: Supports multiple pricing models (fixed price, dynamic pricing, time-of-use) and payment methods for energy transactions

### Schema References

| Schema Type | Description | Schema Definition Link |
|-------------|-------------|----------------------|
| **EnergyResource** | Defines the structure and attributes of energy resources including generation, storage, and consumption assets | [EnergyResource Schema](https://github.com/beckn/protocol-specifications-new/tree/draft_ameetdesh_deg0p5/schema/EnergyResource/v0.2) |
| **EnergyTradeContract** | Outlines energy trade contract details including parties, terms, pricing, and delivery schedules | [EnergyTradeContract Schema](https://github.com/beckn/protocol-specifications-new/tree/draft_ameetdesh_deg0p5/schema/EnergyTradeContract/v0.2) |
| **EnergyTradeDelivery** | Defines energy delivery details including delivery windows, metering data, and fulfillment status | [EnergyTradeDelivery Schema](https://github.com/beckn/protocol-specifications-new/tree/draft_ameetdesh_deg0p5/schema/EnergyTradeDelivery/v0.2) |
| **EnergyTradeOffer** | Defines energy trading offers including available energy, pricing, availability windows, and terms | [EnergyTradeOffer Schema](https://github.com/beckn/protocol-specifications-new/tree/draft_ameetdesh_deg0p5/schema/EnergyTradeOffer/v0.2) |

### Semantic Model

The Energy Peer-to-Peer Trading semantic model maps domain-specific concepts to Beckn Protocol structures as shown in the table below:

| Energy Trading Concept | Beckn Protocol Primitive | Description |
|------------------------|--------------------------|-------------|
| **Energy Resource** | `Item` | Physical or logical entities in the energy ecosystem including generation assets (solar panels, wind turbines), storage systems (batteries), consumption devices, and infrastructure |
| **Energy Producer** | `Provider` | Organization or entity that generates or supplies energy for trading |
| **Energy Consumer** | `Buyer` | Organization or entity that consumes or purchases energy |
| **Prosumer** | `Provider` / `Buyer` | Entity that can both produce and consume energy, acting as provider or buyer depending on context |
| **Energy Trade Contract** | `Order` | Formalized agreement between energy producer and consumer defining terms, pricing, and delivery schedules |
| **Energy Delivery** | `Fulfillment` | Actual delivery of energy including scheduled delivery windows, metering data, and fulfillment status |
| **Energy Offer** | `Offer` | Available energy for trading including quantity, pricing, time windows, and terms |
| **Energy Intent** | `Intent` | Expression of energy demand or requirements including quantity, timing, and acceptable terms |
| **Location** | `Location` | GPS coordinates, address, and grid location information for energy resources |
| **Energy Pricing** | `PriceSpecification` | Pricing breakdown including base rate, time-of-use rates, taxes, and applicable discounts defined in core.yaml PriceSpecification component |
| **Metering Data** | `Fulfillment.tracking` | Energy consumption and generation metrics (kWh) tracked during delivery and fulfillment |

