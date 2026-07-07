from flask import Blueprint, send_from_directory
from config import THUMB_DIR, BASE_DIR

file_bp = Blueprint("file", __name__)

@file_bp.route("/thumb/<path:filename>")
def serve_thumb(filename):
    return send_from_directory(THUMB_DIR, filename)

@file_bp.route("/image/<path:filename>")
def serve_image(filename):
    return send_from_directory(BASE_DIR, filename)
