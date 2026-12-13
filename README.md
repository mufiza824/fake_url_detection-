 Fake URL Detection System

 About the Project

Fake URL Detection is a web-based application developed to identify potentially fake, suspicious, and malicious URLs. The system helps users check website links before opening them and protects them from potential phishing attacks.

The project uses Machine Learning and URL-based security features to analyze URLs and classify them as Safe, Suspicious, or Fake.

Features
 👤 User Features

- User Registration and Login
- URL Detection and Analysis
- Safe, Suspicious, and Fake URL Classification
- Risk Score and Detection Reasons
- Scan History
- Personal Dashboard
- Profile Management
- Change Password

 🛡️ Admin Features

- Admin Login
- Admin Dashboard
- Manage Users
- View Scan History
- Admin Notifications
- User Activity Monitoring

  Technologies Used

**Frontend:**

- HTML
- CSS
- JavaScript

**Backend:**

- Python
- FastAPI

**Database:**

- MySQL

**Machine Learning:**

- Pandas
- Scikit-learn
- Random Forest Classifier

**Tools:**

- Visual Studio Code
- GitHub

## ⚙️ Installation and Setup

1. Clone the repository:

```bash
https://github.com/mufiza824/fake_url_detection-.git
```

2. Open the project folder:

```bash
cd fake_url_detection
```

3. Install the required packages:

```bash
pip install fastapi uvicorn mysql-connector-python pandas scikit-learn jinja2 itsdangerous
```

4. Configure your MySQL database and update the database connection settings.

5. Run the application:

```bash
py -m uvicorn fake_url:app --reload
```

6. Open your browser and visit:

```text
http://127.0.0.1:8000
```

## 📊 Machine Learning Model

The project uses a Random Forest Classifier to analyze URL features and help identify potentially malicious links.

The dataset contains benign and malicious URLs for model training and testing.

## 🔮 Future Improvements

- Email Notifications
- Improved URL Detection Accuracy
- More Advanced Phishing Detection
- Additional Security Features
- Improved User Experience

## 💡 Suggestions and Feedback

Suggestions and contributions are welcome!

If you find any bugs or have ideas for new features, feel free to share your feedback through GitHub Issues.

## 👩‍💻 Project Information

**Project Name:** Fake URL Detection

**Project Type:** MCA Academic Project

**Developed Using:** Python, FastAPI, MySQL and Machine Learning

---

⭐ If you find this project useful, don't forget to star the repository!
