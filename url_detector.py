
from urllib.parse import urlparse
from ipaddress import ip_address
import re
import pickle
from pathlib import Path


# =====================================
# LOAD TRAINED ML MODEL
# =====================================

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "url_model.pkl"

with open(MODEL_PATH, "rb") as file:
    ml_model = pickle.load(file)


# =====================================
# ML FEATURE EXTRACTION
# =====================================

def extract_features(url):

    parsed = urlparse(
        url if "://" in url else "http://" + url
    )

    hostname = parsed.hostname or ""

    try:
        ip_address(hostname)
        has_ip = 1
    except ValueError:
        has_ip = 0

    features = [
        len(url),
        1 if url.lower().startswith("https://") else 0,
        has_ip,
        1 if "@" in url else 0,
        url.count("."),
        url.count("-"),
        url.count("//"),
        sum(
            word in url.lower()
            for word in [
                "login", "verify", "account",
                "bank", "password"
            ]
        )
    ]

    return [features]


# =====================================
# MAIN URL DETECTION
# =====================================

def check_url(url):

    score = 0
    reasons = []

    # 1. Basic input validation

    if not isinstance(url, str) or not url.strip():
        return {
            "status": "Invalid",
            "score": 0,
            "reasons": ["URL cannot be empty"]
        }

    url = url.strip()

    if any(char.isspace() for char in url):
        return {
            "status": "Invalid",
            "score": 0,
            "reasons": ["URL cannot contain spaces"]
        }

    if "://" not in url:
        url = "https://" + url

    try:
        parsed_url = urlparse(url)
        hostname = parsed_url.hostname

        if (
            parsed_url.scheme.lower() not in ["http", "https"]
            or not hostname
            or not parsed_url.netloc
            or parsed_url.port == 0
        ):
            raise ValueError

    except ValueError:
        return {
            "status": "Invalid",
            "score": 0,
            "reasons": ["Invalid URL format"]
        }

    hostname = hostname.lower().rstrip(".")

    # 2. IP and domain validation

    is_ip = False

    try:
        ip_address(hostname)
        is_ip = True
    except ValueError:
        pass

    if not is_ip:

        if "." not in hostname:
            return {
                "status": "Invalid",
                "score": 0,
                "reasons": ["Invalid website domain name"]
            }

        labels = hostname.split(".")

        if any(
            not label
            or len(label) > 63
            or not re.fullmatch(
                r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?",
                label
            )
            for label in labels
        ):
            return {
                "status": "Invalid",
                "score": 0,
                "reasons": ["Invalid domain name format"]
            }

        if len(labels[-1]) < 2:
            return {
                "status": "Invalid",
                "score": 0,
                "reasons": ["Invalid domain extension"]
            }

    # =====================================
    # 3. RULE-BASED DETECTION
    # =====================================

    if parsed_url.scheme.lower() != "https":
        score += 15
        reasons.append("Website does not use HTTPS")

    if "@" in parsed_url.netloc:
        score += 25
        reasons.append("URL contains @ symbol")

    if len(url) > 100:
        score += 10
        reasons.append("URL length is unusually long")

    keywords = [
        "login", "verify", "verification", "update",
        "secure", "account", "password", "bank",
        "confirm", "free", "bonus", "gift", "winner"
    ]

    found_keywords = [
        keyword for keyword in keywords
        if keyword in url.lower()
    ]

    if found_keywords:
        score += min(len(found_keywords) * 5, 25)
        reasons.append(
            "Suspicious keywords found: "
            + ", ".join(found_keywords)
        )

    if is_ip:
        score += 30
        reasons.append(
            "URL uses an IP address instead of a domain"
        )

    suspicious_tlds = [
        ".tk", ".ml", ".ga", ".cf", ".gq", ".top", ".xyz"
    ]

    if hostname.endswith(tuple(suspicious_tlds)):
        score += 15
        reasons.append(
            "URL uses a less commonly trusted domain extension"
        )

    if not is_ip and len(hostname.split(".")) >= 5:
        score += 20
        reasons.append(
            "URL has an unusually long subdomain"
        )

    shorteners = [
        "bit.ly", "tinyurl.com", "t.co",
        "is.gd", "cutt.ly", "rb.gy"
    ]

    if hostname in shorteners:
        score += 15
        reasons.append("URL uses a shortened link")

    # =====================================
    # 4. MACHINE LEARNING PREDICTION
    # =====================================

    ml_features = extract_features(url)

    ml_prediction = int(
        ml_model.predict(ml_features)[0]
    )

    ml_probability = ml_model.predict_proba(
        ml_features
    )[0][1]

    # =====================================
    # 5. HYBRID FINAL SCORE
    # =====================================

    rule_score = min(score, 100)

    ml_score = round(ml_probability * 100)

    final_score = round(
        (rule_score * 0.5) + (ml_score * 0.5)
    )

    if final_score >= 60:
        status = "Fake"

    elif final_score >= 30:
        status = "Suspicious"

    else:
        status = "Safe"

    # =====================================
    # 6. STATUS-BASED ML REASONS
    # =====================================

    if ml_prediction == 1:

        if status == "Fake":
            reasons.append(
                "The URL contains multiple indicators commonly associated with phishing websites."
            )

        elif status == "Suspicious":
            reasons.append(
                "The URL shows some unusual characteristics that may indicate a potential security risk."
            )

    elif status == "Safe":

        reasons.append("URL Appears Legitimate")
        reasons.append("No major phishing indicators were detected.")
        reasons.append("The URL appears to have a low risk score.")

    return {
        "status": status,
        "score": final_score,
        "reasons": reasons
    }
