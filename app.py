"""
===========================================================================
app.py -- Smart Heart Monitoring: Application Launcher
===========================================================================
Simply imports and runs the Flask app from smart-heart-monitor/api.py.
All API endpoints + dashboard are served on http://127.0.0.1:5000.
===========================================================================
"""

import os
import sys

# Point to the smart-heart-monitor directory
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart-heart-monitor"))

if __name__ == "__main__":
    # Run the main API server (which now includes the dashboard)
    from api import app as flask_app
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    print(f"Starting Smart Heart Monitor on http://127.0.0.1:{port}/dashboard")
    flask_app.run(host="127.0.0.1", port=port, debug=debug)