from flask import Flask, render_template, request, send_file
from cryptography.fernet import Fernet
import os

app = Flask(__name__)

# Folder for uploads
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Create key once and reuse
KEY_FILE = "secret.key"
if not os.path.exists(KEY_FILE):
    with open(KEY_FILE, "wb") as key_file:
        key_file.write(Fernet.generate_key())

with open(KEY_FILE, "rb") as key_file:
    key = key_file.read()

cipher = Fernet(key)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/encrypt', methods=['POST'])
def encrypt_file():
    file = request.files['file']
    if not file:
        return "⚠️ Please upload a file first."

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    with open(filepath, 'rb') as f:
        data = f.read()

    encrypted_data = cipher.encrypt(data)
    encrypted_path = filepath + ".enc"

    with open(encrypted_path, 'wb') as f:
        f.write(encrypted_data)

    return send_file(encrypted_path, as_attachment=True)

@app.route('/decrypt', methods=['POST'])
def decrypt_file():
    file = request.files['file']
    if not file:
        return "⚠️ Please upload a file first."

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(filepath)

    with open(filepath, 'rb') as f:
        data = f.read()

    try:
        decrypted_data = cipher.decrypt(data)
    except Exception:
        return "❌ Invalid or corrupted encrypted file!"

    decrypted_path = filepath.replace(".enc", "_decrypted.txt")

    with open(decrypted_path, 'wb') as f:
        f.write(decrypted_data)

    return send_file(decrypted_path, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
