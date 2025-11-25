import streamlit as st
from datetime import datetime

#Data Collections

#1: Dictionary to save parking spots where (spot_id) is the key.
# Each key holds a boolean value, True = reserved spot, False = Empty spot (initial state)
if "spots" not in st.session_state:
    st.session_state.spots = {} 
    for section in ['A', 'B', 'C']:
        for num in range(1, 11):
            spot_id = f"{section}{num}"
            st.session_state.spots[spot_id] = False
        

#2:  Dictionary to save ongoing reservations and customers informations where (spot_id) is the key.
# Structured in this way: customers[spot_id] = {"name": name, "phone": phone,"car":[car_num,car_letter], "start_time": None} 
# "car" = list
if "customers" not in st.session_state:
    st.session_state.customers = {}



#Functions


#1: Takes int and returns boolean: 
# True if the phone number is: (1) All digits (2) Strats with 05  (3) 10 digits long
def is_valid_phone(phone):
    return phone.isdigit() and phone.startswith("05") and len(phone) == 10


#2: Takes int, str and returns boolean:
# Uses lambda function to check and returns True if: (1) car numbers are all digits (2) Car letters are all alphabetics
def is_valid_car(car_num,car_letter): 
       check = lambda CN, CL: CN.isdigit() and CL.isalpha()
       return check(car_num, car_letter)


#3: Takes int, str and returns boolean:
# compares car num and car letter recived with every value in the (list) stored in "car" key
# True if the plate aleardy exists, a plate is only allowed to have 1 reservation
def is_plate_exist(car_num,car_letter):
    for data in st.session_state.customers.values():
        if (data["car"][0].strip()==car_num.strip() and data["car"][1].strip().lower()==car_letter.strip().lower()):
            return True 
    return False

#4: Takes car number and car letters, returns boolean and message
# Checks if the car plate is valid: 1-3 letters, 1-4 digits
# Returns (True, "Valid plate") if valid, otherwise (False, error message)
def validate_plate(car_num,car_letter):

    letters =car_letter.strip()
    numbers = car_num.strip()

    if len(letters) < 1 or len(letters) > 3:
        return False, "Letters must be between 1 and 3 characters."

    if len(numbers) < 1 or len(numbers) > 4:
        return False, "Numbers must be between 1 and 4 digits."

    return True,"Valid plate"


#5: Takes str, str, int, int, srt and returns boolean, str:
#Makes reservation based on conditions on enterd information + starts timer for customer
def reserve_spot(spot_id, name, phone, car_num,car_letter):

    car_num_ = car_num.strip()    
    car_letter_= car_letter.strip()

    # Taken spot
    if st.session_state.spots[spot_id]:
        return False, "❌ This spot is already reserved!"

    # If the user left an empty field
    if name.strip() == "" or phone.strip() == "" or car_num.strip() == "" or car_letter.strip() == "":
        return False, "❌ All fields are required."

    # Calls is_valid_phone() for entry validation
    if not is_valid_phone(phone):
        return False, "❌ The phone  number must start with 05 and be 10 digits."
     
    # Calls is_valid_car() for entry validation
    if not is_valid_car(car_num,car_letter): 
        return False,"❌ The plate number format is invalid. Please enter a correct car number and letter."
    
    #Checks if the car plate is valid
    valid, msg = validate_plate(car_num, car_letter)
    if not valid:
        return False, f"❌ {msg}"

    # Checks if the car already has an ongoing reservation    
    if is_plate_exist(car_num,car_letter):
        return False,"❌ A reservation for this car already exists."
    
    
    st.session_state.spots[spot_id] = True  # Reserve the spot by setting: true
    st.session_state.customers[spot_id] = { # Save entered information in the customer dictionary
        "name": name,
        "phone": phone,
        "car":[car_num_,car_letter_],
        "start_time": datetime.now(),  # Timer starts when reservation is made to calculate fee
    }

    return True, "🎉 All set! The reservation is confirmed."

# 6: Takes str returns str:
# Calculate the time difference between (start time for the specified spot) and Now
# Then calculates the total fee + Free spot by setting spot_id = False
def free_spot(spot_id):
    
    total_message = ""

    # take customer info stored in the selected spot from customers dictionary
    customer = st.session_state.customers.get(spot_id) 
    if customer and "start_time" in customer:
        start_time = customer["start_time"]
        end_time = datetime.now()
        duration = end_time - start_time

# Converting time into minutes for mimicing.
        total_seconds = duration.total_seconds()
        minutes = max(1, int(total_seconds // 60))  #  At least one min

# Mimicing minutes as an hour.
        hours = minutes

# price is 20 SAR for the first 2h, then +5 SAR per hour
        if hours <= 2:
            total = 20
        else:
            total = 20 + 5 * (hours - 2)


        total_message = f"Reservation Summary: Spot {spot_id} – Duration: {hours} hour(s) | Total Amount: {total} SAR."

    # Empty spot and delete data
    st.session_state.spots[spot_id] = False
    st.session_state.customers.pop(spot_id, None)

    return total_message


#-------------------------------------------------------------------------------------------

#UI
st.title("🚗 Parking Management System")
st.markdown(" ") #Line

# a Set containing the navigation menu, then store selection in page
page = st.sidebar.selectbox("Menu", ["View Parking", "Reserve a Spot", "Reservations List"])


#Page 1: View Parking 
if page == "View Parking":
    st.markdown(" ") #Line
    st.header("Parking Spots")

    sections = ['A', 'B', 'C']  # Parking Areas Are: A,B,C

    for section in sections:
        st.subheader(f"📍 Area {section}")   # Area Name
        st.write("") #line

        # Bringing and storing only Area's spots from 1-10 where it strats with same section letter. s = section
        section_spots = {s: st.session_state.spots[s] for s in st.session_state.spots if s.startswith(section)}

        cols = st.columns(5) # 10 spots meaning 2 rows
        index = 0

        for spot, status in section_spots.items():
            col = cols[index % 5]

            color = "red" if status else "green"  #if true then reserved therefore RED, otherwise Available Therefore GREEN
            label = "Reserved" if status else "Available" # Label to display on the spot
            
            # Parking simulation
            col.markdown(
                    f"""
                          <div style="
                          background:{color};
                          color:white;
                          padding:70px 8px;
                          margin:10px;
                          border-radius:8px;
                          text-align:center;
                          font-weight:bold;
                          width:100%;
                          font-size:14px;
                          height:auto;">
                          {spot}<br>{label}
                          </div>
                         """,
                        unsafe_allow_html=True
                        )
            index += 1

        st.write("---") 
  
        
#Page 2:Reserve Spot 
elif page == "Reserve a Spot":
    st.markdown(" ") #Line
    st.header("Reserve a Parking Spot")
    
    #Message with prices
    st.info("Price:  20 SAR for the first 2 hours - 5 SAR per additional hour.")

    # where s is the key(spot_id) and booked is the boolean value (False is available) 
    # we store (keys) that has the value (false)
    available = [s for s, booked in st.session_state.spots.items() if not booked]

    if not available: # list of available spot is empty
        st.error("❌ No available spots.")
    else:
        spot = st.selectbox("Choose a spot:", available) #push (available list) into the select box
        name = st.text_input("Customer Name", placeholder="e.g: Sarah") #input
        phone = st.text_input("Phone Number (05xxxxxxxx)", placeholder="05xxxxxxxx")
        car_num = st.text_input("Car Plate Number", placeholder="e.g: 1437")
        car_letter = st.text_input("Car Plate letter", placeholder="e.g: ASD")

        if st.button("Reserve"): # button to confirm reservation
            # calling this method that returns boolean, str
            ok, msg = reserve_spot(spot, name, phone, car_num,car_letter) 
            if ok:
                st.success(msg) #prints msg
                st.balloons()   #prints effect
            else:
                st.error(msg)   #prints msg


#Page 3:Reservations List 
elif page == "Reservations List":
    st.markdown(" ") #Line
    st.header("📋 Current Reservations")

     # if customers dictionary is empty
    if not st.session_state.customers:
        st.info("No reservations yet.")
    else:
        for spot in list(st.session_state.customers.keys()): #take only keys(spot_id) from customers Dictionary to adress it one by one
           data = st.session_state.customers[spot] # Adress each spot usinf for loop and stor customer information in (data)
           st.subheader(spot)
           st.write(f"👤  Name:  {data['name']}")
           st.write(f"📱  Phone:  {data['phone']}")
           st.write(f"🚘 Car Plate:  {data['car'][0]} {data['car'][1]}") # adressin the list stored in "car"
           st.write(f"⏱ Start time:  {data['start_time'].strftime('%m-%d - %I:%M %p')}") # displayin it in month-day - hour:min format

           if st.button(f"Free {spot}"): #Button to free spot and calculate fees
                message = free_spot(spot) #returns fees message 
                if message:
                    st.success(message)   # always true with fee message
                    st.success("✔ Spot is now free.") 
                st.balloons()
