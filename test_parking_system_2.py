import pytest
from datetime import datetime, timedelta
import streamlit as st



@pytest.fixture(autouse=True)
def setup_session_state():

    for key in list(st.session_state.keys()):
        del st.session_state[key]
    
    st.session_state.spots = {}
    for section in ['A', 'B', 'C']:
        for num in range(1, 11):
            spot_id = f"{section}{num}"
            st.session_state.spots[spot_id] = False
    
    st.session_state.customers = {}
    
    yield
    
    for key in list(st.session_state.keys()):
        del st.session_state[key]



def is_valid_phone(phone):
    """يتحقق أن رقم الجوال يبدأ بـ 05 وطوله 10"""
    return phone.isdigit() and phone.startswith("05") and len(phone) == 10


def is_valid_car(car_num, car_letter):
    check = lambda CN, CL: CN.isdigit() and CL.isalpha()
    return check(car_num, car_letter)


def is_plate_exist(car_num, car_letter):
    for data in st.session_state.customers.values():
        if (data["car"][0].strip() == car_num.strip() and 
            data["car"][1].strip().lower() == car_letter.strip().lower()):
            return True
    return False


def reserve_spot(spot_id, name, phone, car_num, car_letter):
    car_num_ = car_num.strip()
    car_letter_ = car_letter.strip()
    
    if st.session_state.spots[spot_id]:
        return False, "❌ This spot is already reserved!"

    if name.strip() == "" or phone.strip() == "" or car_num.strip() == "" or car_letter.strip() == "":
        return False, "❌ All fields are required."

    if not is_valid_phone(phone):
        return False, "❌ The phone  number must start with 05 and be 10 digits."
     
    if not is_valid_car(car_num, car_letter):
        return False, "❌ The plate number format is invalid. Please enter a correct car number and letter."
        
    if is_plate_exist(car_num, car_letter):
        return False, "❌ A reservation for this car already exists."

    st.session_state.spots[spot_id] = True
    st.session_state.customers[spot_id] = {
        "name": name,
        "phone": phone,
        "car": [car_num_, car_letter_],
        "start_time": datetime.now(),
    }

    return True, "🎉 All set! The reservation is confirmed."


def free_spot(spot_id):
    """إلغاء الحجز + حساب السعر"""
    total_message = ""

    customer = st.session_state.customers.get(spot_id)
    if customer and "start_time" in customer:
        start_time = customer["start_time"]
        end_time = datetime.now()
        duration = end_time - start_time

        total_seconds = duration.total_seconds()
        minutes = max(1, int(total_seconds // 60))
        hours = minutes

        if hours <= 2:
            total = 20
        else:
            total = 20 + 5 * (hours - 2)

        total_message = f"Reservation Summary: Spot {spot_id} – Duration: {hours} hour(s) | Total Amount: {total} SAR."

    st.session_state.spots[spot_id] = False
    st.session_state.customers.pop(spot_id, None)

    return total_message




class TestCarValidation:
    
    def test_valid_car_plate(self):
        assert is_valid_car("1234", "ABC") == True
        assert is_valid_car("5678", "XYZ") == True
        assert is_valid_car("9999", "AAA") == True
    
    def test_invalid_car_number_with_letters(self):
        assert is_valid_car("ABC", "XYZ") == False
        assert is_valid_car("12A4", "ABC") == False
        assert is_valid_car("1a34", "XYZ") == False
    
    def test_invalid_car_letter_with_digits(self):
        assert is_valid_car("1234", "123") == False
        assert is_valid_car("5678", "A12") == False
        assert is_valid_car("9999", "XY3") == False
    
    def test_invalid_both_car_number_and_letter(self):
        assert is_valid_car("ABC", "123") == False
        assert is_valid_car("", "") == False
    
    def test_empty_car_number(self):
        assert is_valid_car("", "ABC") == False
    
    def test_empty_car_letter(self):
        assert is_valid_car("1234", "") == False
    
    def test_car_with_special_characters(self):
        assert is_valid_car("12-34", "ABC") == False
        assert is_valid_car("1234", "A-BC") == False
        assert is_valid_car("12 34", "ABC") == False


class TestPhoneValidation:
    
    def test_valid_phone(self):
        assert is_valid_phone("0501234567") == True
        assert is_valid_phone("0551234567") == True
        assert is_valid_phone("0591234567") == True
    
    def test_invalid_phone_not_starting_with_05(self):
        assert is_valid_phone("0401234567") == False
        assert is_valid_phone("1501234567") == False
        assert is_valid_phone("5012345678") == False
    
    def test_invalid_phone_wrong_length(self):
        assert is_valid_phone("050123456") == False  
        assert is_valid_phone("05012345678") == False 
        assert is_valid_phone("05") == False
    
    def test_invalid_phone_with_letters(self):
        assert is_valid_phone("050123456a") == False
        assert is_valid_phone("050-123-4567") == False
        assert is_valid_phone("050 123 4567") == False
    
    def test_empty_phone(self):
        assert is_valid_phone("") == False


class TestSpotInitialization:
    
    def test_total_spots_count(self):
        assert len(st.session_state.spots) == 30
    
    def test_all_spots_initially_available(self):
        for spot, status in st.session_state.spots.items():
            assert status == False
    
    def test_spot_sections_exist(self):
        sections = {'A', 'B', 'C'}
        found_sections = {spot[0] for spot in st.session_state.spots.keys()}
        assert found_sections == sections
    
    def test_spot_numbering(self):
        for section in ['A', 'B', 'C']:
            for num in range(1, 11):
                spot_id = f"{section}{num}"
                assert spot_id in st.session_state.spots


class TestReservation:
    def test_successful_reservation(self):
        success, msg = reserve_spot("A1", "Abdullah Alharbi", "0501234567", "1234", "ABC")
        
        assert success == True
        assert "confirmed" in msg.lower()
        assert st.session_state.spots["A1"] == True
        assert "A1" in st.session_state.customers
        assert st.session_state.customers["A1"]["name"] == "Abdullah Alharbi"
        assert st.session_state.customers["A1"]["phone"] == "0501234567"
        assert st.session_state.customers["A1"]["car"] == ["1234", "ABC"]
    
    def test_reservation_already_reserved_spot(self):
        reserve_spot("A1", "Abdullah", "0501234567", "1234", "ABC")
        
        success, msg = reserve_spot("A1", "Abdullah", "0551234567", "5678", "XYZ")
        
        assert success == False
        assert "already reserved" in msg.lower()
    
    def test_reservation_with_empty_name(self):
        success, msg = reserve_spot("A1", "", "0501234567", "1234", "ABC")

        assert success == False
        assert "required" in msg.lower()
    
    def test_reservation_with_empty_phone(self):
        success, msg = reserve_spot("A1", "Abdullah", "", "1234", "ABC")
        
        assert success == False
        assert "required" in msg.lower()
    
    def test_reservation_with_invalid_phone(self):
        success, msg = reserve_spot("A1", "Abdullah", "0401234567", "1234", "ABC")
        
        assert success == False
        assert "05" in msg
    
    def test_reservation_with_invalid_car_number(self):
        success, msg = reserve_spot("A1", "Abdullah", "0501234567", "ABC", "XYZ")
        
        assert success == False
        assert "invalid" in msg.lower() or "format" in msg.lower()
    
    def test_reservation_with_invalid_car_letter(self):
        success, msg = reserve_spot("A1", "Abdullah", "0501234567", "1234", "123")
        
        assert success == False
        assert "invalid" in msg.lower() or "format" in msg.lower()
    
    def test_duplicate_car_plate_reservation(self):
        reserve_spot("A1", "Abdullah Alharbi", "0501234567", "1234", "ABC")
        
        success, msg = reserve_spot("B1", "Abdullah Alharbi", "0501234567", "1234", "ABC")
        
        assert success == False
        assert "already" in msg.lower()
    
    def test_multiple_different_reservations(self):
        success1, _ = reserve_spot("A1", "Abdullah", "0501234567", "1234", "ABC")
        success2, _ = reserve_spot("B1", "Ahmed", "0551234567", "5678", "XYZ")
        success3, _ = reserve_spot("C1", "Omar", "0591234567", "9999", "DEF")
        
        assert success1 == True
        assert success2 == True
        assert success3 == True
        assert len(st.session_state.customers) == 3


class TestPlateExistence:
    
    def test_plate_not_exist_initially(self):
        assert is_plate_exist("1234", "ABC") == False
    
    def test_plate_exists_after_reservation(self):
        reserve_spot("A1", "Abdullah", "0501234567", "1234", "ABC")
        
        assert is_plate_exist("1234", "ABC") == True
    
    def test_plate_case_insensitive(self):
        reserve_spot("A1", "Abdullah", "0501234567", "1234", "ABC")
        
        assert is_plate_exist("1234", "abc") == True
        assert is_plate_exist("1234", "AbC") == True
    
    def test_plate_with_spaces(self):
        reserve_spot("A1", "Abdullah", "0501234567", "1234", "ABC")
        
        assert is_plate_exist(" 1234 ", " ABC ") == True


class TestFreeSpot:
    
    def test_free_spot_basic(self):
        reserve_spot("A1", "Abdullah", "0501234567", "1234", "ABC")
        
        message = free_spot("A1")
        
        assert st.session_state.spots["A1"] == False
        assert "A1" not in st.session_state.customers
        assert "SAR" in message
    
    def test_free_spot_payment_calculation_2_hours(self):
        reserve_spot("A1", "Abdullah", "0501234567", "1234", "ABC")
        st.session_state.customers["A1"]["start_time"] = datetime.now() - timedelta(minutes=2)
        
        message = free_spot("A1")
        assert "20 SAR" in message
        assert "2 hour" in message
    
    def test_free_spot_payment_calculation_more_than_2_hours(self):
        reserve_spot("A1", "Abdullah", "0501234567", "1234", "ABC")
        st.session_state.customers["A1"]["start_time"] = datetime.now() - timedelta(minutes=5)
        
        message = free_spot("A1")
        assert "35 SAR" in message
        assert "5 hour" in message
    
    def test_free_empty_spot(self):
        message = free_spot("A1")
        assert st.session_state.spots["A1"] == False
        assert message == ""
    
    def test_free_spot_allows_new_reservation(self):
        reserve_spot("A1", "Abdullah", "0501234567", "1234", "ABC")
        free_spot("A1")
        success, msg = reserve_spot("A1", "Ahmed", "0551234567", "5678", "XYZ")
        assert success == True
    
    def test_free_spot_allows_same_car_to_reserve_again(self):
        reserve_spot("A1", "Abdullah", "0501234567", "1234", "ABC")
        free_spot("A1")
        success, msg = reserve_spot("B1", "Abdullah", "0501234567", "1234", "ABC")
        assert success == True


class TestIntegrationScenarios:
    
    def test_full_parking_scenario(self):
        assert st.session_state.spots["A1"] == False
        success, msg = reserve_spot("A1", "Abdullah", "0501234567", "1234", "ABC")
        assert success == True

        assert st.session_state.spots["A1"] == True

        payment_msg = free_spot("A1")
        assert "SAR" in payment_msg
        
        assert st.session_state.spots["A1"] == False
    
    def test_multiple_customers_scenario(self):
        reserve_spot("A1", "Abdullah", "0501111111", "1111", "AAA")
        reserve_spot("B5", "ahmad", "0502222222", "2222", "BBB")
        reserve_spot("C10", "Khalid", "0503333333", "3333", "CCC")
        
        assert len(st.session_state.customers) == 3
        
        free_spot("B5")
        
        assert len(st.session_state.customers) == 2
        assert st.session_state.spots["B5"] == False
        
        success, _ = reserve_spot("B5", "omar", "0504444444", "4444", "DDD")
        assert success == True
        assert len(st.session_state.customers) == 3
    
    def test_all_spots_filled_scenario(self):
        spot_list = list(st.session_state.spots.keys())
        
        for i, spot in enumerate(spot_list):
            phone = f"050{i:07d}" 
            car_num = str(1000 + i)
            car_letter = chr(65 + (i % 26)) 
            reserve_spot(spot, f"Customer{i}", phone, car_num, car_letter)
        
        available_spots = [s for s, booked in st.session_state.spots.items() if not booked]
        assert len(available_spots) == 0
        assert len(st.session_state.customers) == 30
        
        free_spot("A1")
        
        available_spots = [s for s, booked in st.session_state.spots.items() if not booked]
        assert len(available_spots) == 1
        assert "A1" in available_spots


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
