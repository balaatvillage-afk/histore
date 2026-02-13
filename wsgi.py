import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from histore_app import create_app
app = create_app()
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
