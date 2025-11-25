# P1-TQA
Week 1 project at Tuwaiq Academy
Parking Management System:

Check out: https://parking-system.streamlit.app/

This README explains the full logic, structure, and workflow of the
Parking Management System.
------------------------------------------------------------------------

Data Collections

1. spots Dictionary

Stores all parking spaces.
- Key: spot_id (e.g., "A1", "B5").
- Value:
- True → Reserved (Red)
- False → Available (Green)

Parking areas are divided into: A, B, C, each containing 10 spots.

------------------------------------------------------------------------

2. customers Dictionary

Holds all active reservations.
- Key: spot_id.
- Value: Dictionary containing:

    {
      "name": name,
      "phone": phone,
      "car": [car_num, car_letter],
      "start_time": datetime.now()
    }

-   "car" stores plate number & letters inside a list.

------------------------------------------------------------------------

Functions:

1. is_valid_phone(phone) --> boolean

Validates the phone number by applying 3 rules:
1. Must contain digits only
2️. Must start with "05"
3️. Must be exactly 10 digits

------------------------------------------------------------------------

2. is_valid_car(car_num, car_letter) --> boolean

Uses a lambda function to verify:
- car_num → digits only
- car_letter → alphabet only

    check = lambda CN, CL: CN.isdigit() and CL.isalpha()

------------------------------------------------------------------------

3. is_plate_exist(car_num, car_letter) --> boolean

Checks if a car already has an active reservation.
Compares:

stored ["car"][0] == entered car_num  
stored ["car"][1] == entered car_letter

Prevents duplicate reservations for the same car.

------------------------------------------------------------------------

4. reserve_spot() --> (boolean, message)

Handles reservation logic with 5 validations:

1.  Spot must be empty
2.  No empty input fields
3.  Valid phone number
4.  Valid plate number/letters
5.  Plate not already in the system

If valid: - Reserves the spot
- Stores customer information in customers Dictionary.
- Starts timer using datetime.now() to calculate fees.

Returns a success or error message.

------------------------------------------------------------------------

5. free_spot(spot_id) --> str

Used to: 
- Calculate total parking fee 
- Free the selected spot
- Remove customer data

Pricing:
- First 2 hours --> 20 SAR
- Each additional hour --> +5 SAR

Time mimics hours as minutes.

------------------------------------------------------------------------

User Interface (UI)

Page 1: View Parking

Displays all parking spots with colors:
- Green --> Available
- Red --> Reserved

Grouped by area: A, B, C.

Each spot shows: - Spot ID for 10 parking spots + Status Label

------------------------------------------------------------------------

Page 2: Reserve a Spot

Includes:
- Price information
- Dropdown showing available spots only
- Customer input fields: name, phone, plate number & letters

Validation messages.

------------------------------------------------------------------------

Page 3: Reservations List

Shows all active reservations with: 
- Name
- Phone
- Car Plate
- Start Time (formatted as: MM-DD - HH:MM AM/PM)

Includes a button to free the spot, calculate fees, and print a summary.

------------------------------------------------------------------------


Summary

This project creates a fully interactive parking reservation system
using Streamlit with live validation, reservation logic, fee
calculation, and a visual parking layout.

There is: 
- Data storage
- Validation logic
- Reservation processing
- UI rendering
