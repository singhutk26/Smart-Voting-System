from flask import Flask, request, jsonify
from flask_cors import CORS

import secrets
import numpy as np

from datetime import datetime

from firebase_config import db
from face_auth import get_face_encoding, compare_faces


app = Flask(__name__)
CORS(app)


# =========================
# HOME ROUTE
# =========================
@app.route("/")
def home():
    return "Smart Voting System Backend Running"



# =========================
# GENERATE SECURE PIN
# =========================
def generate_pin():
    return str(secrets.randbelow(900000) + 100000)



# =========================
# REGISTER USER
# =========================
@app.route("/register", methods=["POST"])
def register():

    try:

        data = request.json

        name = data.get("name")
        email = data.get("email")
        phone = data.get("phone")
        username = data.get("username")
        password = data.get("password")
        aadhar = data.get("aadhar")
        face_image = data.get("face_image")


        # BASIC VALIDATION
        if not all([name, email, phone, username, password, aadhar, face_image]):
            return jsonify({
                "status": "error",
                "msg": "All fields required"
            })


        # CHECK USERNAME EXISTS
        users_ref = db.collection("users")

        query = users_ref.where(
            "username",
            "==",
            username
        ).get()

        if len(query) > 0:

            return jsonify({
                "status": "error",
                "msg": "Username already exists"
            })


        # =========================
        # FACE ENCODING
        # =========================

        encoding = get_face_encoding(face_image)


        # STRICT SINGLE FACE CHECK

        if encoding is None:
            return jsonify({
                "status": "error",
                "msg": "No face detected. Only one person allowed."
            })


        if isinstance(encoding, str):

            if encoding == "MULTIPLE":
                return jsonify({
                    "status": "error",
                    "msg": "Multiple faces detected. Only one person allowed."
                })

            if encoding == "NO_FACE":
                return jsonify({
                    "status": "error",
                    "msg": "No face detected."
                })


        if not isinstance(encoding, np.ndarray):
            return jsonify({
                "status": "error",
                "msg": "Face encoding failed"
            })


        # =========================
        # GENERATE PIN
        # =========================

        pin = generate_pin()


        # =========================
        # SAVE USER
        # =========================

        user_data = {

            "name": name,
            "email": email,
            "phone": phone,
            "username": username,
            "password": password,
            "aadhar": aadhar,

            # convert numpy to list
            "face_encoding": encoding.tolist(),

            "security_pin": pin,

            "has_voted": False

        }


        db.collection("users").add(user_data)


        return jsonify({

            "status": "success",
            "msg": "Registration successful",
            "security_pin": pin

        })


    except Exception as e:

        print("REGISTER ERROR:", e)

        return jsonify({

            "status": "error",
            "msg": "Registration failed"

        })



# =========================
# LOGIN USER
# =========================
@app.route("/login", methods=["POST"])
def login():

    try:

        data = request.json

        username = data.get("username")
        password = data.get("password")

        users = db.collection("users") \
                  .where("username","==",username) \
                  .get()

        if len(users) == 0:

            return jsonify({
                "status": "error",
                "msg": "User not found"
            })

        user = users[0].to_dict()

        if user["password"] != password:

            return jsonify({
                "status": "error",
                "msg": "Wrong password"
            })

        return jsonify({
            "status": "success",
            "msg": "Login successful"
        })

    except Exception as e:

        print("LOGIN ERROR:", e)

        return jsonify({
            "status": "error",
            "msg": "Login failed"
        })

# =========================
# VERIFY AADHAR
# =========================
@app.route("/verify_aadhar", methods=["POST"])
def verify_aadhar():

    try:

        data = request.json

        username = data.get("username")
        aadhar = data.get("aadhar")

        if not username or not aadhar:

            return jsonify({
                "status": "error",
                "msg": "Missing data"
            })

        users = db.collection("users") \
                  .where("username", "==", username) \
                  .get()

        if len(users) == 0:

            return jsonify({
                "status": "error",
                "msg": "User not found"
            })

        user = users[0].to_dict()

        if user.get("aadhar") == aadhar:

            return jsonify({
                "status": "success"
            })

        else:

            return jsonify({
                "status": "error",
                "msg": "Aadhar incorrect"
            })

    except Exception as e:

        print("AADHAR VERIFY ERROR:", e)

        return jsonify({
            "status": "error",
            "msg": "Verification failed"
        })


# =========================
# VERIFY FACE
# =========================
@app.route("/verify_face", methods=["POST"])
def verify_face():

    try:

        data = request.json

        username = data.get("username")
        captured_face = data.get("face_image")

        users = db.collection("users") \
                  .where("username","==",username) \
                  .get()

        if len(users) == 0:

            return jsonify({
                "status": "error",
                "msg": "User not found"
            })

        user = users[0].to_dict()

        stored_encoding = np.array(user["face_encoding"])

        result = compare_faces(stored_encoding, captured_face)


        if result == True:

            return jsonify({
                "status": "success",
                "msg": "Face verified"
            })


        elif result == "MULTIPLE":

            return jsonify({
                "status": "error",
                "msg": "Multiple faces detected"
            })


        elif result == "NO_FACE":

            return jsonify({
                "status": "error",
                "msg": "No face detected"
            })


        else:

            return jsonify({
                "status": "error",
                "msg": "Face not recognized"
            })


    except Exception as e:

        print("FACE VERIFY ERROR:", e)

        return jsonify({
            "status": "error"
        })

# =========================
# SUBMIT VOTE (PIN OR FACE)
# =========================
@app.route("/vote", methods=["POST"])
def vote():

    try:

        data = request.json

        username = data.get("username")
        candidate = data.get("candidate")
        pin = data.get("pin")
        face_image = data.get("face_image")

        if not username or not candidate:

            return jsonify({
                "status": "error",
                "msg": "Username and candidate required"
            })


        users = db.collection("users") \
                  .where("username", "==", username) \
                  .get()

        if len(users) == 0:

            return jsonify({
                "status": "error",
                "msg": "User not found"
            })


        user_doc = users[0]
        user = user_doc.to_dict()


        if user.get("has_voted") == True:

            return jsonify({
                "status": "error",
                "msg": "You already voted"
            })


        verified = False


        # PIN verification
        if pin:

            if pin == user.get("security_pin"):
                verified = True

            else:
                return jsonify({
                    "status": "error",
                    "msg": "Wrong PIN"
                })


        # Face verification
        elif face_image:

            stored_encoding = np.array(user.get("face_encoding"))

            result = compare_faces(
                stored_encoding,
                face_image
            )

            if result == True:
                verified = True

            else:
                return jsonify({
                    "status": "error",
                    "msg": "Face verification failed"
                })


        else:

            return jsonify({
                "status": "error",
                "msg": "PIN or Face required"
            })


        # SAVE VOTE
        vote_data = {

            "username": username,
            "candidate": candidate,
            "timestamp": datetime.now()

        }

        db.collection("votes").add(vote_data)


        user_doc.reference.update({
            "has_voted": True
        })


        return jsonify({

            "status": "success",
            "msg": "Vote submitted successfully"

        })


    except Exception as e:

        print("VOTE ERROR:", e)

        return jsonify({

            "status": "error",
            "msg": "Vote failed"

        })
# =========================
# ADMIN LOGIN
# =========================
@app.route("/admin_login", methods=["POST"])
def admin_login():

    try:

        data = request.json

        username = data.get("username")
        password = data.get("password")

        if not username or not password:

            return jsonify({
                "status": "error",
                "msg": "Missing credentials"
            })

        # change credentials if needed
        ADMIN_USERNAME = "admin"
        ADMIN_PASSWORD = "admin123"

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:

            return jsonify({
                "status": "success",
                "msg": "Admin login successful"
            })

        else:

            return jsonify({
                "status": "error",
                "msg": "Invalid admin credentials"
            })

    except Exception as e:

        print("ADMIN LOGIN ERROR:", e)

        return jsonify({
            "status": "error",
            "msg": "Login failed"
        })

# =========================
# ADD CANDIDATE (ADMIN)
# =========================
@app.route("/admin/add_candidate", methods=["POST"])
def add_candidate():

    try:

        data = request.json

        name = data.get("name")
        party = data.get("party")
        symbol = data.get("symbol")

        if not name or not party:

            return jsonify({
                "status": "error",
                "msg": "Name and party required"
            })

        candidate_data = {
            "name": name,
            "party": party,
            "symbol": symbol if symbol else ""
        }

        db.collection("candidates").add(candidate_data)

        return jsonify({
            "status": "success",
            "msg": "Candidate added successfully"
        })

    except Exception as e:

        print("ADD CANDIDATE ERROR:", e)

        return jsonify({
            "status": "error",
            "msg": "Failed to add candidate"
        })


# =========================
# GET CANDIDATES
# =========================
@app.route("/get_candidates", methods=["GET"])
def get_candidates():

    try:

        candidates = db.collection("candidates").get()

        result = []

        for candidate in candidates:

            data = candidate.to_dict()

            result.append({
                "id": candidate.id,
                "name": data.get("name"),
                "party": data.get("party"),
                "symbol": data.get("symbol")
            })

        return jsonify({
            "status": "success",
            "candidates": result
        })

    except Exception as e:

        print("GET CANDIDATES ERROR:", e)

        return jsonify({
            "status": "error",
            "candidates": []
        })


# =========================
# DELETE CANDIDATE (ADMIN)
# =========================
@app.route("/admin/delete_candidate", methods=["POST"])
def delete_candidate():

    try:

        data = request.json

        candidate_id = data.get("id")

        db.collection("candidates").document(candidate_id).delete()

        return jsonify({
            "status": "success",
            "msg": "Candidate deleted"
        })

    except Exception as e:

        print("DELETE CANDIDATE ERROR:", e)

        return jsonify({
            "status": "error"
        })

# =========================
# RUN SERVER
# =========================
if __name__ == "__main__":

    app.run(debug=True)
