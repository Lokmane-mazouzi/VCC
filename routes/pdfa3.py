from flask import Blueprint, request, jsonify, send_file
from auth.jwt_validator import validate_token 
from utils.base64_utils import decode_base64
from services.pdfa3_service import generate_file, extract_files
import io
import base64
from flasgger.utils import swag_from

pdfa3_bp = Blueprint("pdfa3", __name__, url_prefix="/pdf-a3")


def require_auth():
    auth_header = request.headers.get("Authorization")

    if not auth_header:
        return None, ("Missing token", 401)

    try:
        token = auth_header.split(" ")[1]
    except:
        return None, ("Invalid header format", 403)

    decoded = validate_token(token)
    if not decoded:
        return None, ("Invalid token", 403)

    return decoded, None


# =========================
# GENERATE (PDF + BASE64)
# =========================
@pdfa3_bp.route("/generate", methods=["POST"])
@swag_from({
    "consumes": ["application/json"],
    "parameters": [
        {
            "name": "Authorization",
            "in": "header",
            "type": "string",
            "required": True,
            "description": "Bearer <JWT token>"
        },
        {
            "name": "body",
            "in": "body",
            "required": True,
            "schema": {
                "type": "object",
                "properties": {
                    "pdf": {"type": "string"},
                    "xml": {"type": "string"}
                }
            }
        }
    ],
    "responses": {
        200: {"description": "PDF + Base64 returned"}
    }
})
def generate():

    user, err = require_auth()
    if err:
        return jsonify({"error": err[0]}), err[1]

    data = request.get_json()

    if not data or "pdf" not in data or "xml" not in data:
        return jsonify({"error": "Missing pdf or xml"}), 400

    pdf_bytes = decode_base64(data["pdf"])
    xml_bytes = decode_base64(data["xml"])

    if pdf_bytes is None or xml_bytes is None:
        return jsonify({"error": "Invalid base64"}), 400

    xml_filename = "file.xml"

    result = generate_file(pdf_bytes, xml_bytes, xml_filename)

    
    pdf_base64 = base64.b64encode(result).decode("utf-8")

    
    return jsonify({
        "success": True,
        "pdf_base64": pdf_base64,
        "download_ready": True
    })


# =========================
# DOWNLOAD PDF
# =========================
@pdfa3_bp.route("/download", methods=["POST"])
def download():

    data = request.get_json()

    if not data or "pdf_base64" not in data:
        return jsonify({"error": "Missing base64"}), 400

    pdf_bytes = base64.b64decode(data["pdf_base64"])

    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype="application/pdf",
        as_attachment=True,
        download_name="generated.pdf"
    )


# =========================
# EXTRACT (ZIP)
# =========================
import base64
import fitz
from flask import jsonify, request

@pdfa3_bp.route("/extract", methods=["POST"])
def extract():

    user, err = require_auth()
    if err:
        return jsonify({"error": err[0]}), err[1]

    data = request.get_json()

    if not data or "pdf" not in data:
        return jsonify({"error": "Missing pdf"}), 400

    pdf_bytes = decode_base64(data["pdf"])

    if pdf_bytes is None:
        return jsonify({"error": "Invalid base64"}), 400

    doc = fitz.open(stream=pdf_bytes, filetype="pdf")

    
    pdf_b64 = base64.b64encode(pdf_bytes).decode("utf-8")

    xml_b64 = None

 
    if doc.embfile_count() > 0:
        info = doc.embfile_info(0)
        xml_bytes = doc.embfile_get(0)
        xml_b64 = base64.b64encode(xml_bytes).decode("utf-8")

    return jsonify({
        "message": "Extract successful",
        "pdf": pdf_b64,
        "xml": xml_b64
    })