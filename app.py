from pathlib import Path
from uuid import uuid4

import mysql.connector
import numpy as np
import tensorflow as tf
from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from mysql.connector import Error as MySQLError
from PIL import Image, UnidentifiedImageError
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "secret_key_123"
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

# ---------------- PATHS ----------------
BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "brain_tumor_model.h5"
UPLOAD_FOLDER = BASE_DIR / "uploads"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}


def allowed_image(filename: str) -> bool:
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


# ---------------- DATABASE ----------------
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="pavilson@123",
        database="brain",
    )


# ---------------- MODEL ----------------
if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")

model = tf.keras.models.load_model(MODEL_PATH)


# ---------------- ROUTES ----------------
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            error = "Please enter both username and password."
        else:
            db = None
            cursor = None
            user = None

            try:
                db = get_db_connection()
                cursor = db.cursor(dictionary=True)
                cursor.execute(
                    "SELECT username, password FROM users WHERE username=%s",
                    (username,),
                )
                user = cursor.fetchone()
            except MySQLError:
                app.logger.exception("Database lookup failed during login")
                error = "Unable to reach the database. Please try again."
            finally:
                if cursor is not None:
                    cursor.close()
                if db is not None:
                    db.close()

            if user and check_password_hash(user["password"], password):
                session["user"] = user["username"]
                return redirect(url_for("dashboard"))

            if error is None:
                error = "Invalid username or password."

    return render_template("login.html", error=error)


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        raw_password = request.form.get("password", "").strip()

        if not username or not email or not raw_password:
            error = "All fields are required."
        else:
            password = generate_password_hash(raw_password)
            db = None
            cursor = None

            try:
                db = get_db_connection()
                cursor = db.cursor()
                cursor.execute(
                    "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                    (username, email, password),
                )
                db.commit()
                return redirect(url_for("login"))
            except MySQLError:
                if db is not None:
                    db.rollback()
                app.logger.exception("Database insert failed during registration")
                error = "Could not create the account. Username or email may already exist."
            finally:
                if cursor is not None:
                    cursor.close()
                if db is not None:
                    db.close()

    return render_template("register.html", error=error)


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template("index.html", username=session.get("user", "Guest"))


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


# ---------------- PREDICTION ----------------
def preprocess_image(path: Path):
    with Image.open(path) as image:
        image = image.convert("RGB").resize((150, 150))
        image_array = np.asarray(image, dtype=np.float32) / 255.0

    return np.expand_dims(image_array, axis=0)


@app.route("/predict", methods=["POST"])
def predict():
    if "user" not in session:
        return jsonify({"error": "Please log in before making a prediction."}), 401

    uploaded_file = request.files.get("image")
    if not uploaded_file or not uploaded_file.filename:
        return jsonify({"error": "No image uploaded."}), 400

    if not allowed_image(uploaded_file.filename):
        return jsonify(
            {
                "error": "Unsupported file type. Please upload PNG, JPG, JPEG, BMP, or WEBP."
            }
        ), 400

    safe_name = secure_filename(uploaded_file.filename) or "upload.png"
    temp_path = UPLOAD_FOLDER / f"{uuid4().hex}_{safe_name}"

    try:
        uploaded_file.save(temp_path)
        image = preprocess_image(temp_path)
        prediction = float(model.predict(image, verbose=0)[0][0])
        result = "Tumor Detected" if prediction > 0.5 else "No Tumor Detected"

        return jsonify(
            {
                "result": result,
                "confidence": round(prediction, 4),
            }
        )
    except UnidentifiedImageError:
        return jsonify({"error": "The uploaded file is not a valid image."}), 400
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"error": "Unable to process the uploaded image."}), 500
    finally:
        temp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    app.run(debug=True)
