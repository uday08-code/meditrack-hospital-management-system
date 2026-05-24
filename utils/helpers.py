def format_appointment_status(value):
    """Format appointment status for display (e.g. noshow -> No Show)."""
    if not value:
        return ""
    if value == "noshow":
        return "No Show"
    return value.replace("_", " ").title()