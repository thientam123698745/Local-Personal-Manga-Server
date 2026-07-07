from .routes.index_routes import index_bp
from .routes.scan_routes import scan_bp
from .routes.file_routes import file_bp

def register_index_blueprint(app):
    app.register_blueprint(index_bp)
    app.register_blueprint(scan_bp)
    app.register_blueprint(file_bp)
