# Smart Voting System

A secure and web-based voting platform that uses multi-factor authentication, including Face Recognition, Aadhaar Verification, and Security PIN validation, to ensure secure and transparent digital voting.

## Features

* User Registration with Aadhaar Verification
* Face Recognition-based Authentication
* Automatic Secure 6-Digit PIN Generation
* Username & Password Login
* Dual Verification before Voting (Face Recognition or Security PIN)
* Duplicate Vote Prevention
* Secure Vote Storage using Firebase Firestore
* Admin Dashboard for Election Management
* Candidate Management System
* Real-Time Election Status Monitoring
* Results Viewing for Administrators
* Modern and Responsive User Interface

## Tech Stack

### Frontend

* HTML5
* CSS3
* JavaScript

### Backend

* Python
* Flask
* Flask-CORS

### Database

* Firebase Firestore

### Biometric Authentication

* Face Recognition
* OpenCV
* face_recognition Library
* face-api.js

## Project Workflow

1. User Registration

   * Enter personal details
   * Aadhaar number submission
   * Face capture and biometric registration
   * Security PIN generation

2. User Login

   * Username and Password authentication
   * Aadhaar verification

3. Voting Process

   * Candidate selection
   * Identity verification using Face Recognition or Security PIN
   * Secure vote submission

4. Vote Management

   * Vote stored securely in Firebase
   * User voting status updated
   * Duplicate voting prevented

5. Administration

   * Start/Stop elections
   * Add or remove candidates
   * Monitor election activity
   * View results

## Project Structure

```bash
Smart-Voting-System/
│
├── Frontend/
│   ├── register.html
│   ├── user-login.html
│   ├── verify-aadhar.html
│   ├── user-dashboard.html
│   ├── vote-select.html
│   ├── vote-verify.html
│   ├── admin-login.html
│   └── admin-dashboard.html
│
├── Backend/
│   ├── app.py
│   ├── face_auth.py
│   ├── firebase_config.py
│   └── requirements.txt
│
├── models/
│
├── Final_Report.pdf
├── Final_PPT.pdf
└── README.md
```

## Installation

### Clone Repository

```bash
git clone https://github.com/your-username/smart-voting-system.git
cd smart-voting-system
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Firebase

1. Create a Firebase Project.
2. Enable Firestore Database.
3. Download Firebase Service Account Credentials.
4. Save the credentials as:

```bash
firebase_key.json
```

5. Update your Firebase configuration.

### Run Backend Server

```bash
python app.py
```

Server will start on:

```bash
http://127.0.0.1:5000
```

### Run Frontend

Open the HTML files using a local server such as VS Code Live Server.

## Security Features

* Face Recognition Authentication
* Aadhaar Verification Layer
* Security PIN Authentication
* Duplicate Vote Prevention
* Role-Based Access Control
* Secure Firebase Data Storage
* Multi-Factor Authentication

## Future Enhancements

* Fingerprint Authentication
* OTP-Based Verification
* Blockchain-Based Vote Storage
* Election Analytics Dashboard
* Mobile Application Support
* End-to-End Encryption
* Cloud Deployment

## Disclaimer

This project is developed for academic and research purposes. It demonstrates secure digital voting concepts using biometric authentication and modern web technologies.

## License

This project is intended for educational purposes only.
