from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
import json
import ipaddress


# ============================================================
# PORT
# ============================================================

PORT = 8003


# ============================================================
# URL ANALYSIS
# ============================================================

def analyze_url(url):

    url = url.strip()

    if url == "":
        return {
            "status": "Invalid",
            "score": 0,
            "reasons": ["Please enter a URL."]
        }

    score = 0
    reasons = []

    # HTTPS
    if not url.lower().startswith("https://"):
        score += 20
        reasons.append("Website is not using HTTPS.")

    # @ symbol
    if "@" in url:
        score += 25
        reasons.append("URL contains @ symbol.")

    # Long URL
    if len(url) > 100:
        score += 15
        reasons.append("URL is unusually long.")

    # Suspicious keywords
    suspicious_words = [
        "login",
        "verify",
        "verification",
        "update",
        "secure",
        "account",
        "password",
        "bank",
        "confirm",
        "free",
        "bonus",
        "gift",
        "winner"
    ]

    found_words = []

    for word in suspicious_words:
        if word in url.lower():
            found_words.append(word)

    if found_words:
        score += min(len(found_words) * 5, 25)
        reasons.append(
            "Suspicious keywords found: "
            + ", ".join(found_words)
        )

    # IP address
    try:
        parsed = urlparse(url)
        hostname = parsed.hostname

        if hostname:
            try:
                ipaddress.ip_address(hostname)
                score += 30
                reasons.append(
                    "URL uses an IP address instead of a domain name."
                )
            except ValueError:
                pass

    except Exception:
        pass

    # Suspicious TLD
    suspicious_tlds = [
        ".tk",
        ".ml",
        ".ga",
        ".cf",
        ".gq",
        ".top",
        ".xyz"
    ]

    for tld in suspicious_tlds:

        if tld in url.lower():
            score += 20
            reasons.append(
                "Suspicious domain extension detected."
            )
            break

    # Too many subdomains
    try:

        parsed = urlparse(url)
        hostname = parsed.hostname

        if hostname:

            parts = hostname.split(".")

            if len(parts) >= 5:
                score += 20
                reasons.append(
                    "URL contains too many subdomains."
                )

    except Exception:
        pass

    # Final result
    if score >= 60:
        status = "Fake"

    elif score >= 30:
        status = "Suspicious"

    else:
        status = "Safe"

    if not reasons:
        reasons.append(
            "No major suspicious patterns detected."
        )

    return {
        "status": status,
        "score": score,
        "reasons": reasons
    }


# ============================================================
# HTML
# ============================================================

HTML = r"""
<!DOCTYPE html>

<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>FakeURL Detector</title>


<style>

/* ============================================================
   RESET
============================================================ */

*{
    margin:0;
    padding:0;
    box-sizing:border-box;
}

html{
    scroll-behavior:smooth;
}

body{
    font-family:Arial, Helvetica, sans-serif;
    background:#ffffff;
    color:#172642;
}


/* ============================================================
   NAVBAR
============================================================ */

.navbar{

    height:76px;

    background:#ffffff;

    display:flex;
    align-items:center;

    padding:0 8.1%;

    border-bottom:1px solid #edf1f6;

    justify-content:space-between;
}


/* LOGO */

.logo{

    display:flex;
    align-items:center;

    gap:11px;

    min-width:300px;
}


.logo-icon{

    width:46px;
    height:52px;

    background:linear-gradient(
        150deg,
        #3267ef,
        #1d4ed1
    );

    clip-path:polygon(
        50% 0%,
        94% 14%,
        94% 58%,
        76% 82%,
        50% 100%,
        24% 82%,
        6% 58%,
        6% 14%
    );

    display:flex;
    align-items:center;
    justify-content:center;

    color:white;

    font-size:22px;
}


.logo-content h2{

    font-size:22px;

    line-height:22px;

    color:#172642;

    font-weight:700;
}


.logo-content h2 span{

    color:#255bd9;
}


.logo-content p{

    font-size:11px;

    color:#59687e;

    margin-top:5px;
}


/* NAV LINKS */

.nav-links{

    display:flex;
    align-items:center;

    gap:35px;

    height:100%;
}


.nav-links a{

    text-decoration:none;

    color:#27364d;

    font-size:14px;

    height:100%;

    display:flex;
    align-items:center;

    position:relative;
}


.nav-links a.active{

    color:#2860df;

    font-weight:600;
}


.nav-links a.active::after{

    content:"";

    position:absolute;

    height:2px;

    background:#2860df;

    left:0;
    right:0;

    bottom:18px;
}


/* TRY NOW */

.try-now{

    text-decoration:none;

    color:white;

    background:linear-gradient(
        135deg,
        #396bf0,
        #2858df
    );

    padding:11px 22px;

    border-radius:25px;

    font-size:14px;

    font-weight:600;

    display:flex;

    align-items:center;

    gap:7px;

    box-shadow:
        0 4px 12px rgba(40,88,223,0.18);
}


/* ============================================================
   HERO
============================================================ */

.hero{

    min-height:407px;

    padding:38px 8.1% 35px;

    display:grid;

    grid-template-columns:51% 49%;

    align-items:center;

    background:
        linear-gradient(
            180deg,
            #f5f9ff 0%,
            #f9fbff 70%,
            #ffffff 100%
        );

    overflow:hidden;
}


/* LEFT SIDE */

.hero-left{

    padding-top:2px;
}


.badge{

    display:inline-flex;

    align-items:center;

    gap:7px;

    background:#e7efff;

    color:#2861d7;

    font-size:12px;

    font-weight:600;

    padding:7px 13px;

    border-radius:20px;

    margin-bottom:18px;
}


.hero-title{

    font-size:43px;

    line-height:1.08;

    letter-spacing:-1px;

    color:#172642;

    margin-bottom:13px;
}


.hero-title .blue{

    color:#2d60e5;
}


.hero-description{

    color:#5d6c83;

    font-size:15px;

    line-height:1.55;

    margin-bottom:20px;
}


/* URL INPUT */

.scanner{

    width:620px;

    height:55px;

    max-width:100%;

    display:flex;

    background:#ffffff;

    border:1px solid #dbe3ee;

    border-radius:10px;

    overflow:hidden;

    box-shadow:
        0 5px 16px rgba(40,65,105,0.08);
}


.link-icon{

    width:52px;

    display:flex;

    align-items:center;

    justify-content:center;

    color:#52657f;

    font-size:20px;
}


.scanner input{

    flex:1;

    border:none;

    outline:none;

    color:#263750;

    font-size:14px;

    min-width:0;
}


.scanner input::placeholder{

    color:#8996a8;
}


.check-btn{

    width:158px;

    border:none;

    background:linear-gradient(
        135deg,
        #3869ef,
        #2555dd
    );

    color:white;

    font-size:14px;

    font-weight:600;

    cursor:pointer;
}


.check-btn:hover{

    background:#1f4fd4;
}


.hero-info{

    margin-top:17px;

    font-size:13px;

    color:#53627a;

    display:flex;

    align-items:center;

    gap:7px;

    font-weight:500;
}


.hero-info .dot{

    color:#8491a4;
}


/* ============================================================
   RIGHT ILLUSTRATION
============================================================ */

.hero-right{

    height:330px;

    position:relative;

    display:flex;

    align-items:center;

    justify-content:center;
}


/* BACKGROUND */

.illustration-bg{

    position:absolute;

    width:440px;

    height:280px;

    background:#edf4ff;

    border-radius:50%;

    opacity:.85;

    transform:rotate(-7deg);
}


/* BROWSER WINDOW */

.browser{

    position:absolute;

    width:390px;

    height:232px;

    background:#ffffff;

    border-radius:11px;

    box-shadow:
        0 15px 35px rgba(35,68,120,0.14);

    left:68px;

    top:48px;

    overflow:hidden;

    z-index:2;
}


.browser-top{

    height:36px;

    background:#0965c8;

    display:flex;

    align-items:center;

    gap:6px;

    padding-left:13px;
}


.browser-dot{

    width:10px;

    height:10px;

    border-radius:50%;

    background:#ffae64;
}


.browser-dot.green{

    background:#55d597;
}


.browser-dot.blue{

    background:#61d3e6;
}


/* ADDRESS BAR */

.address-bar{

    height:39px;

    margin:10px 14px;

    background:#f2f5f9;

    border-radius:6px;

    display:flex;

    align-items:center;

    padding:0 12px;

    color:#53657b;

    font-size:13px;
}


/* SEARCH AREA */

.fake-page{

    position:absolute;

    left:53px;

    top:98px;

    width:250px;

    height:105px;

    background:#f8fafc;

    border-radius:8px;
}


/* FAKE ALERT */

.fake-alert{

    position:absolute;

    left:85px;

    top:113px;

    width:202px;

    height:48px;

    background:#ffe7e7;

    border:2px solid #ef3b45;

    border-radius:9px;

    display:flex;

    align-items:center;

    justify-content:center;

    gap:8px;

    color:#d8242d;

    font-size:13px;

    font-weight:bold;

    z-index:5;
}


.alert-circle{

    width:25px;

    height:25px;

    background:#e6313c;

    color:#ffffff;

    border-radius:50%;

    display:flex;

    align-items:center;

    justify-content:center;

    font-size:16px;
}


/* MAGNIFYING GLASS */

.magnifier{

    position:absolute;

    z-index:6;

    width:105px;

    height:105px;

    border:10px solid #172944;

    border-radius:50%;

    left:35px;

    top:100px;

    transform:rotate(-20deg);
}


.magnifier::after{

    content:"";

    position:absolute;

    width:23px;

    height:65px;

    background:#172944;

    border-radius:8px;

    right:-38px;

    bottom:-48px;
}


/* WARNING */

.warning{

    position:absolute;

    z-index:8;

    right:95px;

    top:91px;

    width:43px;

    height:43px;

    background:#df3039;

    clip-path:polygon(
        50% 0%,
        100% 100%,
        0% 100%
    );

    color:#ffffff;

    display:flex;

    justify-content:center;

    align-items:center;

    padding-top:11px;

    font-size:20px;

    font-weight:bold;
}


/* BIG SHIELD */

.big-shield{

    position:absolute;

    z-index:10;

    right:48px;

    top:5px;

    width:72px;

    height:83px;

    background:linear-gradient(
        145deg,
        #1178dd,
        #0754b5
    );

    clip-path:polygon(
        50% 0,
        94% 14%,
        94% 59%,
        77% 82%,
        50% 100%,
        23% 82%,
        6% 59%,
        6% 14%
    );

    display:flex;

    align-items:center;

    justify-content:center;

    font-size:36px;

    color:#54dda3;
}


/* CHECK LIST */

.check-box{

    position:absolute;

    z-index:12;

    right:-10px;

    bottom:24px;

    width:205px;

    padding:17px 17px;

    background:white;

    border-radius:8px;

    box-shadow:
        0 9px 27px rgba(35,65,115,0.13);
}


.check-item{

    display:flex;

    align-items:center;

    gap:9px;

    color:#2d3b50;

    font-size:11px;

    margin-bottom:11px;
}


.check-item:last-child{

    margin-bottom:0;
}


.check-mark{

    color:#149b83;

    font-size:17px;

    font-weight:bold;
}


/* ============================================================
   FEATURES
============================================================ */

.features-section{

    background:#f9fbfe;

    min-height:211px;

    display:grid;

    grid-template-columns:
        repeat(4,1fr);

    align-items:center;

    padding:25px 8.1% 29px;

    gap:35px;

    border-top:1px solid #f0f3f7;
}


.feature{

    text-align:center;
}


.feature-icon{

    width:58px;

    height:58px;

    margin:0 auto 13px;

    border-radius:50%;

    display:flex;

    align-items:center;

    justify-content:center;

    font-size:25px;

    background:#e8f1ff;

    color:#2360dd;
}


.feature:nth-child(2)
.feature-icon{

    background:#dff8f1;

    color:#169d87;
}


.feature:nth-child(3)
.feature-icon{

    background:#eee9ff;

    color:#6544d9;
}


.feature:nth-child(4)
.feature-icon{

    background:#fff0e5;

    color:#ef7826;
}


.feature h3{

    font-size:16px;

    color:#172642;

    margin-bottom:8px;
}


.feature p{

    max-width:220px;

    margin:auto;

    color:#627087;

    font-size:13px;

    line-height:1.5;
}


/* ============================================================
   HOW IT WORKS
============================================================ */

.how-section{

    background:#ffffff;

    min-height:230px;

    padding:20px 8.1% 27px;

    text-align:center;
}


.how-badge{

    display:inline-block;

    background:#eaf1ff;

    color:#2b60d8;

    border-radius:20px;

    padding:5px 14px;

    font-size:11px;

    font-weight:bold;

    margin-bottom:7px;
}


.how-section h2{

    font-size:29px;

    color:#172642;

    margin-bottom:7px;
}


.how-subtitle{

    color:#65748a;

    font-size:13px;

    margin-bottom:21px;
}


.steps{

    max-width:1000px;

    margin:auto;

    display:grid;

    grid-template-columns:
        repeat(3,1fr);

    gap:60px;

    text-align:left;
}


.step{

    display:flex;

    gap:14px;

    position:relative;
}


.step-number{

    width:38px;

    height:38px;

    min-width:38px;

    border-radius:50%;

    background:#2e61e8;

    color:white;

    display:flex;

    align-items:center;

    justify-content:center;

    font-weight:bold;

    font-size:15px;
}


.step h3{

    color:#172642;

    font-size:14px;

    margin:2px 0 8px;
}


.step p{

    color:#68778d;

    font-size:12px;

    line-height:1.55;

    max-width:230px;
}


.step:not(:last-child)::after{

    content:"→";

    position:absolute;

    right:-48px;

    top:1px;

    font-size:26px;

    color:#d2d9e5;
}


/* ============================================================
   FOOTER
============================================================ */

footer{

    height:99px;

    background:#1b2a4a;

    color:white;

    display:flex;

    flex-direction:column;

    align-items:center;

    justify-content:center;
}


footer h3{

    font-size:15px;

    margin-bottom:9px;
}


footer p{

    font-size:11px;

    color:#aebbd0;
}


/* ============================================================
   RESULT
============================================================ */

#result{

    display:none;

    width:620px;

    max-width:100%;

    margin-top:13px;

    padding:15px 18px;

    background:#ffffff;

    border:1px solid #dce4ed;

    border-radius:9px;

    box-shadow:
        0 7px 20px rgba(30,60,110,0.10);

    text-align:left;
}


.result-title{

    font-size:18px;

    font-weight:bold;

    margin-bottom:5px;
}


.result-score{

    color:#65748a;

    font-size:12px;

    margin-bottom:7px;
}


.result-list{

    margin-left:17px;

    color:#56667d;

    font-size:12px;

    line-height:1.6;
}


.safe{

    color:#159b7b;
}


.suspicious{

    color:#d58016;
}


.fake{

    color:#dc2d38;
}


.invalid{

    color:#dc2d38;
}


/* ============================================================
   MOBILE
============================================================ */

@media(max-width:1100px){

    .navbar{

        padding:0 4%;
    }

    .hero{

        padding-left:5%;
        padding-right:5%;
    }

    .nav-links{

        gap:18px;
    }

    .browser{

        left:20px;
    }

}


@media(max-width:800px){

    .navbar{

        height:auto;

        padding:15px 5%;
    }

    .nav-links{

        display:none;
    }

    .try-now{

        padding:10px 17px;
    }

    .logo{

        min-width:auto;
    }

    .hero{

        grid-template-columns:1fr;

        padding:40px 5%;
    }

    .hero-left{

        width:100%;
    }

    .hero-right{

        margin-top:25px;

        width:100%;
    }

    .features-section{

        grid-template-columns:
            repeat(2,1fr);

        padding:35px 5%;
    }

    .steps{

        grid-template-columns:1fr;

        gap:25px;
    }

    .step:not(:last-child)::after{

        display:none;
    }

}


@media(max-width:500px){

    .hero-title{

        font-size:32px;
    }

    .scanner{

        height:auto;

        flex-direction:column;

        padding:7px;
    }

    .link-icon{

        display:none;
    }

    .scanner input{

        height:45px;

        padding:0 10px;
    }

    .check-btn{

        width:100%;

        height:46px;

        border-radius:7px;
    }

    .hero-right{

        transform:scale(.75);

        margin-top:-25px;

        margin-bottom:-30px;
    }

    .features-section{

        grid-template-columns:1fr;
    }

}

</style>

</head>


<body>


<!-- ============================================================
     NAVBAR
============================================================ -->

<header class="navbar">


    <div class="logo">

        <div class="logo-icon">
            🔗
        </div>

        <div class="logo-content">

            <h2>
                FakeURL <span>Detector</span>
            </h2>

            <p>
                Check • Stay Safe • Browse Confidently
            </p>

        </div>

    </div>


    <nav class="nav-links">

        <a href="#home" class="active">
            Home
        </a>

        <a href="#about">
            About
        </a>

        <a href="#how">
            How It Works
        </a>

        <a href="#features">
            Features
        </a>

        <a href="#contact">
            Contact
        </a>

    </nav>


    <a href="#scanner" class="try-now">

        🛡️

        Try Now

    </a>


</header>


<!-- ============================================================
     HERO
============================================================ -->

<section class="hero" id="home">


    <!-- LEFT -->

    <div class="hero-left">


        <div class="badge">

            🛡️

            Stay Away from Phishing & Scams

        </div>


        <h1 class="hero-title">

            Detect <span class="blue">Fake URLs</span>

            <br>

            Before You Click

        </h1>


        <p class="hero-description">

            Paste any URL and instantly check if it's safe
            or potentially fake.<br>

            Protect yourself from phishing, scams, and
            malicious websites.

        </p>


        <!-- URL SCANNER -->

        <div class="scanner" id="scanner">


            <div class="link-icon">
                🔗
            </div>


            <input
                type="text"
                id="urlInput"
                placeholder="Enter a URL (e.g. https://example.com)"
            >


            <button
                class="check-btn"
                onclick="checkURL()"
            >

                🔍 &nbsp; Check URL

            </button>


        </div>


        <div class="hero-info">

            🛡️ 100% Free

            <span class="dot">•</span>

            Fast

            <span class="dot">•</span>

            Easy to Use

        </div>


        <div id="result"></div>


    </div>


    <!-- RIGHT -->

    <div class="hero-right">


        <div class="illustration-bg"></div>


        <div class="browser">


            <div class="browser-top">

                <div class="browser-dot"></div>

                <div class="browser-dot green"></div>

                <div class="browser-dot blue"></div>

            </div>


            <div class="address-bar">

                🔒 &nbsp; https://example.com

            </div>


            <div class="fake-page"></div>


            <div class="fake-alert">

                <div class="alert-circle">
                    !
                </div>

                Fake URL Detected

            </div>


            <div class="magnifier"></div>


            <div class="warning">
                !
            </div>


            <div class="big-shield">
                ◇
            </div>


        </div>


        <div class="check-box">


            <div class="check-item">

                <span class="check-mark">✓</span>

                Check for phishing

            </div>


            <div class="check-item">

                <span class="check-mark">✓</span>

                Detect suspicious patterns

            </div>


            <div class="check-item">

                <span class="check-mark">✓</span>

                Analyze domain details

            </div>


            <div class="check-item">

                <span class="check-mark">✓</span>

                Keep you safe

            </div>


        </div>


    </div>


</section>


<!-- ============================================================
     FEATURES
============================================================ -->

<section class="features-section" id="features">


    <div class="feature">


        <div class="feature-icon">
            🛡️
        </div>


        <h3>
            Phishing Detection
        </h3>


        <p>
            Finds known phishing domains
            and suspicious patterns.
        </p>


    </div>


    <div class="feature">


        <div class="feature-icon">
            🔗
        </div>


        <h3>
            Domain Analysis
        </h3>


        <p>
            Checks domain age, registration
            and other risk factors.
        </p>


    </div>


    <div class="feature">


        <div class="feature-icon">
            🐞
        </div>


        <h3>
            Malware Check
        </h3>


        <p>
            Detects links that may lead to
            malicious content.
        </p>


    </div>


    <div class="feature">


        <div class="feature-icon">
            ⚡
        </div>


        <h3>
            Instant Results
        </h3>


        <p>
            Get a clear verdict in
            seconds.
        </p>


    </div>


</section>


<!-- ============================================================
     HOW IT WORKS
============================================================ -->

<section class="how-section" id="how">


    <div class="how-badge">
        How It Works
    </div>


    <h2>
        Just 3 Simple Steps
    </h2>


    <p class="how-subtitle">

        Check any URL in seconds and know if it's safe or fake.

    </p>


    <div class="steps">


        <div class="step">


            <div class="step-number">
                1
            </div>


            <div>

                <h3>
                    Paste the URL
                </h3>

                <p>
                    Enter the website link you want
                    to check in the input box.
                </p>

            </div>


        </div>


        <div class="step">


            <div class="step-number">
                2
            </div>


            <div>

                <h3>
                    Click "Check URL"
                </h3>

                <p>
                    Our system will analyze the link
                    in real-time.
                </p>

            </div>


        </div>


        <div class="step">


            <div class="step-number">
                3
            </div>


            <div>

                <h3>
                    Get the Result
                </h3>

                <p>
                    See if the URL is safe or potentially
                    fake, with a detailed report.
                </p>

            </div>


        </div>


    </div>


</section>


<!-- ============================================================
     ABOUT
============================================================ -->

<section
    id="about"
    style="
        padding:50px 8%;
        text-align:center;
        background:#f8fbff;
    "
>


    <h2 style="
        color:#172642;
        font-size:28px;
        margin-bottom:12px;
    ">

        About FakeURL Detector

    </h2>


    <p style="
        max-width:760px;
        margin:auto;
        color:#617087;
        font-size:14px;
        line-height:1.7;
    ">

        FakeURL Detector is a web-based security
        application that helps users identify potentially
        fake, suspicious and phishing URLs before clicking
        them.

    </p>


</section>


<!-- ============================================================
     CONTACT
============================================================ -->

<section
    id="contact"
    style="
        padding:42px 20px;
        text-align:center;
        background:white;
    "
>


    <h2 style="
        color:#172642;
        margin-bottom:9px;
    ">

        Stay Safe Online

    </h2>


    <p style="
        color:#66758b;
        font-size:14px;
    ">

        Check suspicious links before you click them.

    </p>


</section>


<!-- ============================================================
     FOOTER
============================================================ -->

<footer>


    <h3>

        🛡️ &nbsp; Safer Browsing Starts Here

    </h3>


    <p>

        Detect fake URLs. Avoid scams. Stay protected.

    </p>


</footer>


<!-- ============================================================
     JAVASCRIPT
============================================================ -->

<script>


function checkURL(){

    const input =
        document.getElementById("urlInput");

    const url =
        input.value.trim();


    if(url === ""){

        alert("Please enter a URL.");

        input.focus();

        return;
    }


    fetch("/check-url", {

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({
            url:url
        })

    })

    .then(function(response){

        return response.json();

    })

    .then(function(data){

        showResult(data);

    })

    .catch(function(error){

        console.log(error);

        alert(
            "Unable to check the URL. Please try again."
        );

    });

}


function showResult(data){

    const result =
        document.getElementById("result");


    let className =
        data.status.toLowerCase();


    let reasonsHTML = "";


    data.reasons.forEach(function(reason){

        reasonsHTML +=
            "<li>" +
            escapeHTML(reason) +
            "</li>";

    });


    result.style.display = "block";


    result.innerHTML =

        '<div class="result-title ' +
        className +
        '">' +

        escapeHTML(data.status) +
        ' URL' +

        '</div>' +


        '<div class="result-score">' +

        'Risk Score: <strong>' +
        data.score +
        '</strong>' +

        '</div>' +


        '<ul class="result-list">' +

        reasonsHTML +

        '</ul>';


    result.scrollIntoView({
        behavior:"smooth",
        block:"nearest"
    });

}


function escapeHTML(text){

    const div =
        document.createElement("div");

    div.textContent = text;

    return div.innerHTML;

}


document
    .getElementById("urlInput")
    .addEventListener(
        "keypress",
        function(event){

            if(event.key === "Enter"){

                checkURL();

            }

        }
    );

</script>


</body>

</html>
"""


# ============================================================
# SERVER
# ============================================================

class MyHandler(BaseHTTPRequestHandler):


    # --------------------------------------------------------
    # GET REQUEST
    # --------------------------------------------------------

    def do_GET(self):

        if self.path == "/":

            self.send_response(200)

            self.send_header(
                "Content-Type",
                "text/html; charset=utf-8"
            )

            self.end_headers()

            self.wfile.write(
                HTML.encode("utf-8")
            )

        else:

            self.send_response(404)

            self.send_header(
                "Content-Type",
                "text/plain"
            )

            self.end_headers()

            self.wfile.write(
                b"Page Not Found"
            )


    # --------------------------------------------------------
    # POST REQUEST
    # --------------------------------------------------------

    def do_POST(self):

        if self.path == "/check-url":

            try:

                content_length = int(
                    self.headers.get(
                        "Content-Length",
                        0
                    )
                )

                body = self.rfile.read(
                    content_length
                )

                data = json.loads(
                    body.decode("utf-8")
                )

                url = data.get(
                    "url",
                    ""
                )

                result = analyze_url(url)


                self.send_response(200)

                self.send_header(
                    "Content-Type",
                    "application/json"
                )

                self.end_headers()


                self.wfile.write(
                    json.dumps(result).encode("utf-8")
                )


            except Exception as e:

                self.send_response(500)

                self.send_header(
                    "Content-Type",
                    "application/json"
                )

                self.end_headers()


                error = {
                    "status": "Error",
                    "score": 0,
                    "reasons": [str(e)]
                }


                self.wfile.write(
                    json.dumps(error).encode("utf-8")
                )

        else:

            self.send_response(404)

            self.end_headers()


# ============================================================
# START SERVER
# ============================================================

server = HTTPServer(
    ("localhost", PORT),
    MyHandler
)


print()
print("=" * 60)
print("          FakeURL Detector - USER HOME")
print("=" * 60)
print()
print(f"  Server running at: http://localhost:{PORT}")
print()
print("  Press CTRL+C to stop the server.")
print()
print("=" * 60)


server.serve_forever()