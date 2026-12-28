# 🎯 AI Study Focus Tracker

### An Intelligent Study Monitoring & Exam Activity Detection Platform

\<p align="center">   \<strong>Focus Better. Study Smarter. Monitor Intelligently.\</strong> \</p>

\<p align="center">   Python · Streamlit · OpenCV · Computer Vision · SQLite \</p>

---

## 🌐 About the Project

**AI Study Focus Tracker** is a browser-based AI-powered monitoring platform designed to help students understand their study habits and support activity monitoring during online examinations.

Built using Python and computer vision, the application uses a webcam to analyze facial presence, head movements, and eye activity. It translates visual observations into attention states and monitoring events, presenting the results through an interactive web dashboard.

The platform brings together two important use cases:

- **Study Focus Monitoring:** Helps students observe their attention patterns during study sessions.
- **Exam Activity Monitoring:** Identifies selected visual indicators of suspicious activity during examination sessions.

Rather than simply capturing webcam footage, the application processes video frames in real time and converts them into structured session data, attention statistics, and reports.

## ✨ Key Features

### 📚 01. AI Study Mode

A real-time study monitoring environment designed to help students understand their focus patterns.

- Live webcam-based monitoring.
- Face detection and head-pose analysis.
- Eye activity and eye-status monitoring.
- Attention-state estimation.
- Study session duration tracking.
- Pause, resume, and end session controls.
- Recorded attention statistics.

### 📝 02. Intelligent Exam Mode

A webcam-based examination monitoring environment that identifies selected visual activities.

- Face presence detection.
- Multiple-face detection.
- Looking-away activity detection.
- Head-direction monitoring.
- Distraction event tracking.
- Exam session management.

### 📊 03. Interactive Analytics Dashboard

A centralized dashboard for understanding recorded monitoring data.

- Study and examination session statistics.
- Session history.
- Attention performance summaries.
- Monitoring event information.
- Session-based analytics.

### 📄 04. Automated Reporting System

Convert monitoring data into downloadable reports.

- PDF session reports.
- CSV data exports.
- Session duration summaries.
- Attention breakdowns.
- Event history and details.

### 🗄️ 05. Database Management

SQLite integration provides persistent storage for:

- Study sessions.
- Exam sessions.
- Monitoring events.
- Attention statistics.

---

## 🌍 Explore the Web Application

The project provides a web-based interface built with **Streamlit**, allowing users to interact with the monitoring system through a browser.

The application is organized into five main sections:

| Section    | Purpose                                     |
| ---------- | ------------------------------------------- |
| Dashboard  | Central navigation and application overview |
| Study Mode | Real-time study attention monitoring        |
| Exam Mode  | Examination activity monitoring             |
| Analytics  | Visual summaries of monitoring data         |
| Reports    | Session history and downloadable reports    |

### How the Website Works

1. The user opens the application in a web browser.
2. The user selects Study Mode or Exam Mode.
3. The browser requests webcam permission.
4. Video frames are transmitted to the Python application using WebRTC.
5. Computer vision components analyze the incoming frames.
6. Detected states and events are processed by the monitoring system.
7. Session information is stored in an SQLite database.
8. Users can review their monitoring history through Analytics and Reports.

**Local Website Access**

When running locally, Streamlit makes the application available at:

`http://localhost:8501`

The application currently runs locally. A public deployment URL can be added here once hosting is configured.

---

## 🏗️ System Architecture

The application follows a modular architecture that separates computer vision, session management, database operations, and the web interface.

```text
              USER
                |
                v
        STREAMLIT WEB APP
                |
        +-------+-------+
        |               |
        v               v
    STUDY MODE       EXAM MODE
        |               |
        +-------+-------+
                |
                v
          WEBRTC VIDEO
                |
                v
       COMPUTER VISION
                |
        +-------+--------+
        |       |        |
        v       v        v
      FACE    HEAD     EYE
    DETECTION POSE   MONITORING
        |       |        |
        +-------+--------+
                |
                v
       ATTENTION & EVENT
          PROCESSING
                |
                v
        SESSION MANAGER
                |
                v
          SQLITE DATABASE
                |
        +-------+--------+
        |                |
        v                v
     ANALYTICS         REPORTS
                         |
                    PDF / CSV
```

---

## 🛠️ Technology Stack

| Technology       | Application                            |
| ---------------- | -------------------------------------- |
| Python           | Core programming language              |
| Streamlit        | Interactive web application            |
| OpenCV           | Image and video frame processing       |
| MediaPipe        | Facial landmark-based processing       |
| Streamlit-WebRTC | Real-time browser webcam communication |
| SQLite           | Persistent session and event storage   |
| Pandas           | Data handling and analysis             |
| ReportLab        | PDF report generation                  |

---

## 📂 Project Structure

```text
AI-Study-Focus-Tracker/
│
├── app.py
├── app_backup.py
├── camera_test.py
├── requirements.txt
│
├── core/
│   ├── attention_engine.py
│   ├── camera.py
│   ├── eye_detector.py
│   ├── eye_monitor.py
│   ├── face_detection.py
│   └── head_pose.py
│
├── study/
│   ├── event_tracker.py
│   ├── focus_tracker.py
│   ├── session_manager.py
│   ├── webrtc_processor.py
│   └── exam_webrtc_processor.py
│
├── database/
│   └── db_manager.py
│
└── models/
    └── face_landmarker.task
```

---

## ⚙️ Installation & Setup

### Prerequisites

- Python installed on your system.
- Git.
- A webcam.
- A modern web browser.

### 1. Clone the Repository

```bash
git clone https://github.com/meghana-nav/AI-Study-Focus-Tracker.git
```

### 2. Navigate to the Project

```bash
cd AI-Study-Focus-Tracker
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Environment

For Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Launch the Application

```bash
streamlit run app.py
```

Open the local application in your browser:

`http://localhost:8501`

Allow webcam access when prompted.

---

## 🔍 Core Functional Workflow

**Study Monitoring**

Webcam frames → Face detection → Head-pose estimation → Eye monitoring → Attention processing → Session statistics.

**Exam Monitoring**

Webcam frames → Face detection → Face-count verification → Head-direction analysis → Event tracking → Exam session reports.

**Data and Reporting**

Session management → SQLite storage → Analytics → PDF and CSV generation.

---

## 🔐 Privacy & Responsible Use

- Webcam access requires browser permission.
- The current application stores session metadata, attention statistics, and detected events in SQLite.
- The current implementation does not save webcam video recordings.
- Attention estimates and visual event detections are indicators, not definitive judgments of a person's concentration or examination integrity.
- The application should be used with appropriate user awareness and consent.

---

## 🚀 Future Improvements

Potential directions for further development include:

- Cloud-based deployment.
- User authentication and personalized dashboards.
- Long-term study performance analysis.
- Advanced attention trend visualization.
- Improved detection robustness across lighting and camera conditions.
- Secure cloud database integration.
- Personalized study recommendations.

---

## 🎯 Project Objective

The goal of this project is to explore how artificial intelligence and computer vision can be applied to everyday learning environments.

By combining real-time visual processing, structured session tracking, and interactive reporting, the AI Study Focus Tracker demonstrates a practical application of computer vision beyond traditional image classification.

---

## 👩‍💻 Author

**Meghana Nallamothu**

AI Study Focus Tracker
Python | Artificial Intelligence | Computer Vision | Web Development

**GitHub Repository:**
[https://github.com/meghana-nav/AI-Study-Focus-Tracker](https://github.com/meghana-nav/AI-Study-Focus-Tracker)

---

\<p align="center">   \<strong>Built with Python, Computer Vision, and a Focus on Smarter Learning. 🎯\</strong> \</p>
