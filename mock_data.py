"""Mock data for the Health AI Assistant."""

import logging

logger = logging.getLogger(__name__)

# ============================================================
# MOCK DOCTOR DATA
# ============================================================

MOCK_DOCTORS = [
    {
        "provider_id": "DR001",
        "name": "Dr. Sarah Johnson",
        "specialty": "General Practitioner",
        "available_slots": [
            {
                "date": "2025-12-12",
                "weekday": "Friday",
                "time": "09:00 AM"
            },
            {
                "date": "2025-12-12",
                "weekday": "Friday",
                "time": "02:30 PM"
            },
            {
                "date": "2025-12-13",
                "weekday": "Saturday",
                "time": "10:00 AM"
            }
        ]
    },
    {
        "provider_id": "DR002",
        "name": "Dr. Michael Chen",
        "specialty": "Internal Medicine",
        "available_slots": [
            {
                "date": "2025-12-11",
                "weekday": "Thursday",
                "time": "11:00 AM"
            },
            {
                "date": "2025-12-12",
                "weekday": "Friday",
                "time": "03:00 PM"
            },
            {
                "date": "2025-12-15",
                "weekday": "Monday",
                "time": "09:30 AM"
            }
        ]
    },
    {
        "provider_id": "DR003",
        "name": "Dr. Emily Rodriguez",
        "specialty": "Family Medicine",
        "available_slots": [
            {
                "date": "2025-12-10",
                "weekday": "Wednesday",
                "time": "01:00 PM"
            },
            {
                "date": "2025-12-11",
                "weekday": "Thursday",
                "time": "10:30 AM"
            },
            {
                "date": "2025-12-14",
                "weekday": "Sunday",
                "time": "08:00 AM"
            }
        ]
    },
    {
        "provider_id": "DR004",
        "name": "Dr. James Williams",
        "specialty": "Cardiology",
        "available_slots": [
            {
                "date": "2025-12-13",
                "weekday": "Saturday",
                "time": "02:00 PM"
            },
            {
                "date": "2025-12-16",
                "weekday": "Tuesday",
                "time": "11:30 AM"
            },
            {
                "date": "2025-12-17",
                "weekday": "Wednesday",
                "time": "04:00 PM"
            }
        ]
    },
    {
        "provider_id": "DR005",
        "name": "Dr. Lisa Thompson",
        "specialty": "Pediatrics",
        "available_slots": [
            {
                "date": "2025-12-11",
                "weekday": "Thursday",
                "time": "09:00 AM"
            },
            {
                "date": "2025-12-12",
                "weekday": "Friday",
                "time": "01:30 PM"
            },
            {
                "date": "2025-12-16",
                "weekday": "Tuesday",
                "time": "03:30 PM"
            }
        ]
    }
]
