
import pickle
from urllib.parse import urlparse
from ipaddress import ip_address

# Load trained ML model
with open("url_model.pkl", "rb") as file:
    model = pickle.load(file)


def predict_url(url):

    # Add https if missing
    if "://" not in url:
        url = "https://" + url

    parsed_url = urlparse(url)
    hostname = parsed_url.hostname or ""

    # Extract URL features
    url_length = len(url)

    has_https = 1 if parsed_url.scheme == "https" else 0

    try:
        ip_address(hostname)
        has_ip = 1
    except ValueError:
        has_ip = 0

    has_at = 1 if "@" in parsed_url.netloc else 0

    # Prepare features for ML model
    features = [[url_length, has_https, has_ip, has_at]]

    # Predict
    prediction = model.predict(features)[0]

    if prediction == 1:
        return "Phishing"
    else:
        return "Legitimate"


# Take URL from user
url = input("Enter website URL: ")

result = predict_url(url)

print("ML Prediction:", result)
