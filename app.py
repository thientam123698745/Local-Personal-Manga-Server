from flask import Flask
from backend.index import register_index_blueprint   # ✅ import hàm đăng ký blueprint index
from routes.reader import reader_bp                  # ✅ giữ nguyên nếu bạn có module reader riêng

app = Flask(__name__)

# ✅ đăng ký blueprint cho index (gồm index_routes, scan_routes, file_routes)
register_index_blueprint(app)

# ✅ đăng ký thêm blueprint khác (ví dụ reader)
app.register_blueprint(reader_bp)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)
