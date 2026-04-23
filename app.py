from flask import Flask 
from flasgger import Swagger 
from routes.pdfa3 import pdfa3_bp 
from routes.auth import auth_bp 

app = Flask(__name__)

swagger_config = {
    "headers": [],
    "specs": [
        {
            "endpoint": 'apispec_1',
            "route": '/apispec_1.json',
            "rule_filter": lambda rule: True,  # عرض كل routes
            "model_filter": lambda tag: True,
        }
    ],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/apidocs/"
}

swagger = Swagger(app, config=swagger_config)

app.register_blueprint(pdfa3_bp)
app.register_blueprint(auth_bp)

if __name__ == "__main__":
    app.run(debug=True)