from datetime import datetime
from typing import Any

def get_current_time() -> dict[str, Any]:
    """Returns the current date, time, weekday, and year on the system.
    This helps the research agent understand relative times like 'today', 'yesterday', or 'this week'.
    """
    now = datetime.now()
    return {
        "tool": "current_time",
        "iso_format": now.isoformat(),
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "weekday": now.strftime("%A"),
        "year": now.year,
        "month": now.month,
        "day": now.day,
        "formatted": now.strftime("%A, %B %d, %Y %I:%M %p"),
    }
