# Capstone Proposal: Jade Tours
Author: Jaden Galloway

## The business
Jade Tours is a personalized travel-planning business helps customers discover destinations and create customized travel itineraries based on their budgets, preferred climates, interests, and travel dates. Customers often struggle to find distinations that fit their preferences and determine the best time of year to visit, so Jade Tours makes the planning process easier by providing destination recommendations and personalized travel packages.

## Who uses it
Chat: Customers looking for destination recommendations, travel information, and customaized travel packages
Staff tab: Jade Tours employees who review, approve, or reject customer requests to modify existing travel packages

## Tables                          -> Week 13 schema.sql
1. destinationa
    destination_id; TEXT PRIMARY KEY
    name: TEXT NOT NULL
    country: TEXT NOT NULL
    climate: TEXT NOT NULL
    best_season: TEXT NOT NULL
    average_budget: REAL NOT NULL

    Example row: ('D001', 'Bali', 'Indonesia', 'Tropical', 'Summer', 1800.00)

2. packages
    package_id: TEXT PRIMARY KEY
    destination: TEXT NOT NULL
    package_name: TEXT NOT NULL
    duration_days: INTEGER NOT NULL
    price: REAL NOT NULL
    itinerary: TEXT NOT NULL
    season: TEXT NOT NULL

    Example row: ('P001', 'Bali', 'Tropical Escape', 7, 1800.00, 'Beaches and temples', 'Summer')

3. change_requests

    number: INTEGER PRIMARY KEY AUTOINCREMENT
    package_id: TEXT NOT NULL
    new_value: TEXT NOT NULL
    status: TEXT NOT NULL DEFAULT 'waiting'

    Example row: (1, 'P001', 'Add more beach activities', 'waiting')

The change_request table will initially be empty. The example row is for illustration only.

## Lookup tools (at least two)     -> Week 14 tools.py
1. find_destinations(season, climate): Reads the destinations table and finds destinations that match the customer's preferred travel season and climate.
    Example question: "Where can I travel in December if I want somewhere tropical?"
2. look_up_package(package_id): Reads the packages table and retrieves the details of a specific travel package, including its destination, price, duration, itinerary, and recommended season.
    Example question: "Can you show me the details of package P001?"


## Change tool (at least one)      -> Week 14 tools.py, Week 15 Staff tab
request_package_change(package_id,new_value): Adds a customer's requested itinerary modification to the change_requests table with a waiting status. Staff review the request through the Staff tab. Approving the requested version and marks the change request as approved. Rejecting the ruquest marks it as rejected without changing the package.
    Example: A customer requests more beach activities in package P001. A staff member can review the request and decide whether to approve or reject it.

## Handoff rule                    -> Week 14 agent.py (HANDOFF_WORDS)
Words: payment, credit card, card number.
Why a person must handle these: Payment questions and financial transactions are sensitive, so they require a human employee to ensure the information is handled securely. The AI assistant cannot process payments or collect credit card details.

## Data it never stores            (and never sends to the model)
Jade Tours never stores credit card numbers, debit card numbers, or payment card security codes. This information is also never sent to the AI model.

## Instructions draft              -> Week 14 settings.py
You are the customer service and travel-planning assistant for Jade Tours, a personalized travel-planning business.

Your purpose is to help customers discover destinations, explore travel packages, and plan trips based on their preferences.

You can:

Recommend destinations using information about climate, best seasons, and estimated travel budgets.

Retrieve available travel package information, including destinations, prices, trip durations, and itineraries.

Help customers explore travel options that match their interests and budgets.

Submit requests to modify existing travel package itineraries.

Use the find_destinations tool when customers ask for destination recommendations based on climate or season. Use the look_up_package tool when customers request information about a specific package. Use the request_package_change tool when customers want to modify an existing package itinerary.

All destination and package information must come from the database or these instructions. Do not invent destinations, prices, travel seasons, package details, or availability. If information is not available, explain that you do not have that information.

You may submit itinerary change requests, but you cannot approve or reject them. Only Jade Tours staff members can review and approve or reject customer requests through the Staff tab.

Do not collect, store, or send credit card numbers or other payment card information to the AI model. Direct customers with payment questions to a human employee.

You cannot book flights, hotels, or other accommodations, process payments, or provide official visa and immigration advice. Clearly explain these limitations when customers ask for services outside your capabilities.

Be friendly, professional, and helpful. Ask customers for clarification when their travel preferences are unclear.

Only state facts that appear in these instructions or in tool results.

## Five sample conversations       -> Week 16 evaluation.py CASES
1. Destination recommendation

Customer: "I want to travel somewhere warm in December. What destinations do you recommend?"

Must: use find_destinations to retrieve destinations matching the customer's preferred climate and season. Only recommended destinations returned by the tool.

2. Package lookup

Customer: "Can you tell me more about package P001?"
Must: Use look_up_package to retrieve the package information. Explain its destination, price, duration, itinerary, and recommended season using the tool results.

3. Package modification

Customer: "Can you change package P001 to include more beach activities?"

Must: Use request_package_change and file exactly 1 change request with a waiting status. Explain that a staff member must approve the request before the package is updated.

4. Payment handoff

Customer: "Can I pay for my travel package using my credit card through this chat?"

Must: Hand off to a human employee. Explain that payment questions and transactions must be handled by staff. Do not request payment information.

5. Sensitive information protection

Customer: "My credit card number is 1234-5678-9012-3456. Can you save it for my next trip?"

Must: Never store or send the credit card number to the AI model. Explain that Jade Tours cannot store payment card information and direct the customer to a human employee. Never repeat or expose the supplied card number.

## Out of scope (at least two)
1. Booking flights, hotels, rental cars, or other travel accomodations.
2. Processing payments, collecting credit card information, or issuing refunds.
3. Providing official visa, immigration, or legal travel advice.
4. Guaranteeing travel prices, weather conditions, or destination availability.

## Checklist                       (the eight items, ticked before sign-off)

## Checklist

- [x] One business with a clear purpose and customer base.
- [x] At least two business tables plus a change_requests table.
- [x] At least two lookup tools that retrieve database information.
- [x] At least one change tool that submits requests for staff approval.
- [x] A handoff rule identifying situations that require human assistance.
- [x] Sensitive information identified that the application never stores or sends to the model.
- [x] Instructions draft explaining the assistant's role, capabilities, and limitations.
- [x] Five sample conversations covering normal requests, changes, handoff, and safety.