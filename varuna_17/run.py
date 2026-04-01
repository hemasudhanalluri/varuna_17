from backend.app import app
from backend.config import API_HOST, API_PORT, DEBUG


if __name__ == "__main__":
    app.run(host=API_HOST, port=API_PORT, debug=DEBUG)
