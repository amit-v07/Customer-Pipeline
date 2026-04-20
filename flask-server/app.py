from flask import Flask

from routes.customers import bp as customers_bp
from routes.health import bp as health_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(customers_bp, url_prefix="/api")
    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
