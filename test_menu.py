"""Quick test of the interactive menu."""

from mock_data import MOCK_DOCTORS
from ui import interactive_doctor_selection, print_doctors_table

# Display the doctors table
print_doctors_table(MOCK_DOCTORS)

# Test the interactive selection
try:
    selection = interactive_doctor_selection(MOCK_DOCTORS)
    print("\n" + "=" * 50)
    print("SELECTION RESULT:")
    print("=" * 50)
    print(f"Provider ID: {selection['provider_id']}")
    print(f"Doctor: {selection['doctor_name']}")
    print(f"Date/Time: {selection['appointment_datetime']}")
    print(
        f"Display: {selection['weekday']}, {selection['appointment_datetime'].split()[0]} at {selection['display_time']}"
    )
    print("=" * 50)
except KeyboardInterrupt:
    print("\n\nSelection cancelled by user.")
