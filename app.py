""""
Commit 3 | Task 3: Run the Flask development server.
"""
import os
import sys
from pathlib import Path

# Add this folder so imports work without package prefix (like Flask-Basics-Project)
_here = Path(__file__).resolve().parent
if str(_here) not in sys.path:
    sys.path.insert(0, str(_here))

from __init__ import create_app

app = create_app(os.environ.get("FLASK_ENV", "development"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host=os.environ.get("FLASK_RUN_HOST", "0.0.0.0"), port=port, debug=True)
