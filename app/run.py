import os
import sys
import uvicorn

# Ensure project root is on sys.path when running as a script
CURRENT_DIR = os.path.dirname(__file__)
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.main import app

if __name__ == "__main__":
    # Run without reload to avoid import issues on some environments
    uvicorn.run(app, host="127.0.0.1", port=8000, reload=False)


