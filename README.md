**Brain Tumor Detection Web App
A Flask-based web application that detects brain tumors from MRI images using a Convolutional Neural Network (CNN). The system classifies images as “Tumor Detected” or “No Tumor Detected”.

Features
User Registration & Login (MySQL)
Upload MRI images via web interface
Real-time prediction without page reload
CNN-based image classification
Clean and simple UI

Tech Stack
Backend: Flask (Python)
Frontend: HTML, CSS, JavaScript
Database: MySQL
ML Framework: TensorFlow / Keras
Libraries: NumPy, Pillow

Project Structure
brain_tumor_detection_project/
│
├── app.py                  # Main Flask app (auth + prediction)
├── train_model.py          # Model training script
├── model/
│   └── brain_tumor_model.h5
│
├── dataset/
│   ├── yes/
│   └── no/
│
├── templates/
│   ├── login.html
│   ├── register.html
│   └── index.html
│
├── static/
│   ├── css/style.css
│   └── js/script.js
│
└── uploads/               # Temporary image storage


How It Works
User registers and logs in
Uploads an MRI image
Image is processed (resized to 150x150, normalized)
CNN model predicts probability
Result displayed:
> 0.5 → Tumor Detected
≤ 0.5 → No Tumor Detected
>
> images of project:
> <img width="1280" height="581" alt="image" src="https://github.com/user-attachments/assets/2c586192-7008-428a-a26f-2285d61ac139" />
> <img width="1242" height="519" alt="image" src="https://github.com/user-attachments/assets/4be88a2e-015b-412a-b7a3-8f5128ebb2a0" />
> <img width="1263" height="578" alt="image" src="https://github.com/user-attachments/assets/25988cb6-085c-48f7-9dcb-543c5b9004eb" />


