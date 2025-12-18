from flask import Flask, request, jsonify
import base64
import io
from supabase import create_client, Client

app = Flask(__name__)

# Supabase configuration
SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
SUPABASE_KEY = "YOUR_SUPABASE_SERVICE_KEY"
SUPABASE_BUCKET = "images"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

@app.route("/upload-image", methods=["POST"])
def upload_image():
    try:
        data = request.get_json()
        encoded_image = data.get("encoded_image")

        if not encoded_image:
            return jsonify({"error": "No encoded_image found"}), 400

        # Strip metadata if present (e.g., "data:image/jpeg;base64,")
        if "," in encoded_image:
            encoded_image = encoded_image.split(",")[1]

        # Decode base64 → binary
        image_bytes = base64.b64decode(encoded_image)

        # Generate a unique filename
        import uuid
        filename = f"{uuid.uuid4()}.jpg"

        # Upload directly to Supabase storage
        res = supabase.storage.from_(SUPABASE_BUCKET).upload(filename, image_bytes)

        if res.get("error"):
            return jsonify({"error": res["error"]["message"]}), 500

        # Get public URL
        public_url = supabase.storage.from_(SUPABASE_BUCKET).get_public_url(filename)

        return jsonify({"message": "Upload successful", "url": public_url})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
