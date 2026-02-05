# Journey Search Project

This project is a Django application that exposes a REST API for managing flights and searching journeys, including direct and connecting flights.

## Installation

- Navigate to the root folder and install dependencies by running `poetry install`


    Python 3.12 is required

- By default, the project uses SQLite.
    On the first run, apply migrations with `poetry run python onservice/manage.py migrate`


    This will automatically create the SQLite database.

- Start the development server with `poetry run python onservice/manage.py runserver`

    The application will be available at:

    - Base URL: http://localhost:8000
    - Journey search endpoint:
    http://localhost:8000/api/v1/journeys/search/

    A Postman collection is provided for testing:
👉 [Onservice.postman_collection.json](Onservice.postman_collection.json)

## Seeding the Database with Flights

To populate the database with sample flight data, a custom Django management command is provided.

- The script generates flights with different origins, destinations, and frequencies:
👉 [seed_flights.py](./onservice/journeys/management/commands/seed_flights.py)

- Run the following command to seed the database: `poetry run python onservice/manage.py seed_flights`

## API Considerations
### Single Flight Queries

You can query individual flights using the base journeys endpoint `GET /api/v1/journeys/`

Supported filters:

- `origin`
- `destination`
- `departure_time__date`
- `arrival_time__date`
- `flight_number`

### Journey Search Endpoint
Endpoint `GET /api/v1/journeys/search/`

### Required Query Parameters

- `origin` – departure airport code
- `destination` – arrival airport code
- `date` – departure date (YYYY-MM-DD)

If any of these parameters is missing, the API returns a validation error.

### Journey Search Use Case (Direct and Connecting Flights)

The search endpoint is designed to find complete journeys between two locations for a given date.
A journey can consist of:

- 1 flight (direct flight), or
- 2 flights (one connection)

### 1. Direct Flights

The API first searches for direct flights that match:

- Same origin
- Same destination
- Same departure date

Each direct flight is returned as a journey with:

``` json
{
  "connections": 1,
  "path": [
    {
      "flight_number": "...",
      "origin": "...",
      "destination": "...",
      "departure_time": "...",
      "arrival_time": "..."
    }
  ]
}
```

### 2. One-Connection Journeys

If no direct flight is available (or in addition to them), the API also searches for journeys with one connection, following these rules:

#### Step 1: Possible Connection Airports

- Find all destinations reachable from the origin
- Exclude the final destination
- These become candidate connection airports

#### Step 2: First Leg

- Flights from origin → connection
- Must depart on the requested date

#### Step 3: Second Leg

- Flights from connection → destination
- Must depart:
    - After a minimum connection time
    - Before a maximum connection time
    - Within the maximum allowed total journey duration

These constraints are enforced using:
- `MIN_CONNECTION_TIME`
- `MAX_CONNECTION_TIME`
- `MAX_JOURNEY_DURATION`

#### Result Format

Each valid combination is returned as:

``` json
{
  "connections": 2,
  "path": [
    {
      "flight_number": "...",
      "origin": "...",
      "destination": "...",
      "departure_time": "...",
      "arrival_time": "..."
    },
    {
      "flight_number": "...",
      "origin": "...",
      "destination": "...",
      "departure_time": "...",
      "arrival_time": "..."
    }
  ]
}
```

### Response Ordering

- All journeys (direct and connecting) are combined into a single list.
- Results are sorted by total journey duration.
- The response includes:
    - `results`: ordered list of journeys
    - `count`: total number of journeys found

### Notes

- The search endpoint intentionally limits journeys to a maximum of one connection.
- Validation errors are returned if required parameters are missing.
- The logic is implemented using Django ORM queries for clarity and maintainability.