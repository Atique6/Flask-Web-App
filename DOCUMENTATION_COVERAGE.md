# HomeGrid Documentation Coverage

This final SQLite build is designed to represent the entities, relationships, assumptions, and end-user functions from the uploaded HomeGrid EERD, relational-model report, and Report 3.

## Entity types represented

- Property
- Land
- Residential
- Commercial
- Other
- People
- Customer
- Buyer
- Seller
- Real Estate Agent
- Offer
- Purchase
- Utilities
- Development

## Relationship types represented

- Property ownership through `OWN` (many people may own one property; one person may own many properties)
- Recursive property/sub-property structure through `SUBPROPERTY`
- Customer/agent representation through `AGENTFOR`
- Offer/property identifying relationship
- Buyers participating in offers through `BUY`
- Sellers participating in offers through `SELL`
- Accepted offer associated with a purchase
- Agents handling purchases through `HANDLING`
- Property utilities
- Property developments

## Required subtype / participation rules enforced by the application

- A person registers as either a Customer or a Real Estate Agent.
- A Customer must be a Buyer, a Seller, or both.
- A Property must belong to at least one of Land, Residential, Commercial, or Other.
- Property types may overlap.
- An Offer belongs to exactly one Property.
- An Offer must have at least one Buyer and at least one Seller before it can be accepted.
- Offer Number is only unique together with Property ID.
- Purchase Sale Date is only unique together with Property ID.
- A Property may have multiple owners.
- A Property may have multiple parent/super-property relationships and multiple sub-properties.
- A Customer may work with multiple Real Estate Agents and an Agent may represent multiple Customers.
- A Purchase may have multiple handling Real Estate Agents.

## Customer functions represented

- Register
- Login / logout
- Manage personal information
- Manage Buyer/Seller roles and preferences
- Browse and filter properties by type, price, square footage, year built, review status, and sort order
- View property purchase history
- Browse real estate agents
- Add / dismiss real estate agents
- Browse offers relevant to themselves
- Make offers
- Edit active buyer offers
- Accept / reject offers on properties they are selling
- Add properties pending review
- Modify owned properties pending review
- Delete owned properties when database history allows it
- View purchases and sales

## Real Estate Agent functions represented

- Register
- Login / logout
- Manage personal / agency information
- Browse properties
- View property purchase history
- Add customers as clients
- Remove clients
- Browse offers relevant to clients
- Edit offers relevant to clients
- Make offers on behalf of one or more Buyer clients
- Add property records
- Modify property records
- Review pending property records
- Delete properties when database history allows it
- View purchases handled for clients

## SQL update/delete operations represented in the UI/workflows

- Update personal information
- Update a property and review state
- Review a property
- Change / add parent-property relationships
- Update Seller preference
- Update Buyer preference
- Update Realtor agency
- Update Land, Residential, and Commercial subtype information
- Update active offers
- Close competing offers after an accepted offer
- Reject offers
- Record closing price in Purchase
- Transfer property ownership after acceptance
- Remove sub-property relationships through property editing
- Remove utilities through property editing
- Remove developments through property editing
- Delete property when allowed
- End client-realtor relationship
- Delete user when foreign-key history allows it

## Application-only fields

The documentation did not define authentication or presentation fields. The working website therefore adds:

- `people.password` for login authentication
- `property.title`, `city`, `province`, `current_price`, and `image_filename` for displaying listings
- `offer.status` and `created_at` to make the offer workflow understandable in the UI

These fields supplement rather than replace the documented database design.
