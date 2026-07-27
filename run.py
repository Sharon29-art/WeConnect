from app import create_app
import os
from flask_cors import CORS

config_name = os.getenv('APP_SETTINGS')

app = create_app(config_name)

CORS(app, resources={r"/*": {"origins": "*"}})

if __name__ == '__main__':
    app.run(host='0.0.0.0',port=8081)