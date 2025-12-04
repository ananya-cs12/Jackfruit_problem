from flask import Flask, render_template, request
import re
import math

app = Flask(__name__)

# ---------- PASSWORD LOGIC (entropy + crackability) ---------- #
def evaluate_password(password: str):
    score = 0
    suggestions = []

    if not password:
        return {
            "score": 0,
            "label": "No Password Entered",
            "message": "At least give me *something* to judge 💀",
            "suggestions": ["Type a password to analyze it."],
            "entropy_bits": 0.0,
            "crack_profile": "No entropy – empty input."
        }

    length = len(password)

    # Length scoring
    if length >= 16:
        score += 40
    elif length >= 12:
        score += 30
    elif length >= 8:
        score += 20
    else:
        score += 5
        suggestions.append("Use at least 12–16 characters.")

    # Character diversity + track charset
    lower = bool(re.search(r"[a-z]", password))
    upper = bool(re.search(r"[A-Z]", password))
    digit = bool(re.search(r"\d", password))
    special = bool(re.search(r"[^\w\s]", password))

    if lower:
        score += 10
    else:
        suggestions.append("Add some lowercase letters.")

    if upper:
        score += 10
    else:
        suggestions.append("Throw in some UPPERCASE letters.")

    if digit:
        score += 10
    else:
        suggestions.append("Add a few numbers (0–9).")

    if special:
        score += 10
    else:
        suggestions.append("Use special symbols like ! @ # $ %.")

    # Penalty for common passwords
    common_passwords = {
        "password", "123456", "123456789", "qwerty",
        "letmein", "iloveyou", "admin", "welcome",
        "password1", "12345678", "qwerty123", "123123"
    }
    if password.lower() in common_passwords:
        score -= 35
        suggestions.append("This password is basically on every hacker’s wishlist 💀.")

    # Penalty for obvious patterns
    if re.fullmatch(r"(.)\1{3,}", password):
        score -= 20
        suggestions.append("Avoid repeating the same character again and again.")

    if password.isdigit() and length <= 8:
        score -= 15
        suggestions.append("Only numbers + short length = instant hack material.")

    if re.search(r"(1234|abcd|qwer|password)", password.lower()):
        score -= 10
        suggestions.append("Avoid obvious patterns like '1234', 'abcd', 'password' etc.")

    # Estimate entropy (bits) based on charset * length
    charset_size = 0
    if lower:
        charset_size += 26
    if upper:
        charset_size += 26
    if digit:
        charset_size += 10
    if special:
        charset_size += 32  # rough estimate of special characters

    if charset_size == 0:
        entropy_bits = 0.0
    else:
        entropy_bits = length * math.log2(charset_size)

    entropy_bits = round(entropy_bits, 1)

    # Map entropy to "crack profile"
    if entropy_bits < 28:
        crack_profile = "Very weak – brute-forceable in seconds/minutes."
    elif entropy_bits < 36:
        crack_profile = "Weak – consumer hardware can crack this relatively quickly."
    elif entropy_bits < 60:
        crack_profile = "Moderate – requires serious effort or targeted attack."
    elif entropy_bits < 80:
        crack_profile = "Strong – highly resistant to offline brute-force attacks."
    else:
        crack_profile = "Very strong – practically uncrackable by brute force today."

    # Clamp score
    score = max(0, min(100, score))

    # Label + fun message
    if score < 30:
        label = "CYBER DISASTER ⚠️"
        message = "Bro… this password is begging to get hacked 💀. Change it ASAP."
    elif score < 60:
        label = "VULNERABLE 😬"
        message = "Not the worst, but a mid hacker with free time can crack this."
    elif score < 80:
        label = "ALMOST SECURE 🔒"
        message = "Pretty decent! A few tweaks and you’ll be uncrackable."
    else:
        label = "CYBER NINJA 🥷✨"
        message = "Okay encryption queen/king, this one SLAPS. Very hard to crack."

    if not suggestions:
        suggestions.append("You’re doing great. Just don’t reuse this password anywhere.")

    return {
        "score": score,
        "label": label,
        "message": message,
        "suggestions": suggestions,
        "entropy_bits": entropy_bits,
        "crack_profile": crack_profile
    }


# ---------- HABITS / BEHAVIOUR LOGIC (dimension-wise) ---------- #
def evaluate_behaviour(form_data):
    # dimension scores, each out of 100
    dims = {
        "account_security": 70,
        "click_hygiene": 70,
        "device_security": 70,
        "network_hygiene": 70
    }

    # Q1: Reuse passwords?
    reuse = form_data.get("reuse_passwords")
    if reuse == "often":
        dims["account_security"] -= 35
    elif reuse == "sometimes":
        dims["account_security"] -= 15
    elif reuse == "never":
        dims["account_security"] += 10

    # Q2: 2FA usage
    twofa = form_data.get("twofa")
    if twofa == "always":
        dims["account_security"] += 20
    elif twofa == "sometimes":
        dims["account_security"] += 5
    else:
        dims["account_security"] -= 15

    # Q3: clicking random links
    links = form_data.get("click_links")
    if links == "yes":
        dims["click_hygiene"] -= 30
    elif links == "sometimes":
        dims["click_hygiene"] -= 15
    else:
        dims["click_hygiene"] += 5

    # Q4: public Wi-Fi use
    wifi = form_data.get("public_wifi")
    if wifi == "banking":
        dims["network_hygiene"] -= 35
    elif wifi == "normal":
        dims["network_hygiene"] -= 15
    elif wifi == "vpn":
        dims["network_hygiene"] += 15

    # Q5: device locking
    lock = form_data.get("device_lock")
    if lock == "none":
        dims["device_security"] -= 25
    elif lock == "pin":
        dims["device_security"] += 5
    elif lock == "strong":
        dims["device_security"] += 15

    # clamp each 0–100
    for k in dims:
        dims[k] = max(0, min(100, dims[k]))

    # overall = average
    score = round(sum(dims.values()) / len(dims))

    if score < 30:
        archetype = "Walking Data Breach 🧨"
        message = "One phishing mail and it’s game over. You NEED to fix your habits."
    elif score < 60:
        archetype = "Average Civilian 😶"
        message = "You’re not totally doomed, but hackers wouldn’t struggle much."
    elif score < 80:
        archetype = "Cautious Netizen 🛡️"
        message = "You’re fairly aware. A few upgrades and you’re golden."
    else:
        archetype = "Cyber Guardian 👾"
        message = "You’re more secure than most people on the internet. Respect."

    tips = []
    if reuse != "never":
        tips.append("Rotate passwords and stop reusing the same one everywhere.")
    if twofa != "always":
        tips.append("Enable 2FA on email, banking and main socials immediately.")
    if links != "no":
        tips.append("Treat every unexpected link as sus until proven safe.")
    if wifi in ["banking", "normal"]:
        tips.append("Avoid sensitive logins on public Wi-Fi or use a VPN.")
    if lock != "strong":
        tips.append("Upgrade device lock to a strong PIN/pattern or biometrics.")

    if not tips:
        tips.append("Your hygiene is solid. Just stay updated on new scam patterns.")

    return {
        "score": score,
        "archetype": archetype,
        "message": message,
        "tips": tips,
        "dimensions": dims
    }


# ---------- CRYPTO LAB (Caesar cipher sandbox) ---------- #
def caesar_cipher(text, shift, mode="encrypt"):
    if not text:
        return ""

    try:
        shift = int(shift)
    except (TypeError, ValueError):
        shift = 0

    if mode == "decrypt":
        shift = -shift

    out = []
    for ch in text:
        if "a" <= ch <= "z":
            base = ord("a")
            out.append(chr((ord(ch) - base + shift) % 26 + base))
        elif "A" <= ch <= "Z":
            base = ord("A")
            out.append(chr((ord(ch) - base + shift) % 26 + base))
        else:
            out.append(ch)

    return "".join(out)


# ---------- PHISHING MESSAGE ANALYZER (feature-based) ---------- #
def analyze_phishing(message: str):
    if not message:
        return {
            "score": 0,
            "label": "No Text Provided",
            "message": "Paste the email / DM / message you want to analyze.",
            "red_flags": [],
            "feature_scores": {}
        }

    text = message.lower()
    score = 80  # start optimistic, subtract per red flag
    red_flags = []
    feature_scores = {
        "urgency": 0,
        "reward_bait": 0,
        "fear_threat": 0,
        "sensitive_request": 0,
        "link_risk": 0
    }

    # urgency phrases
    urgency_keywords = [
        "urgent", "immediately", "asap", "right now",
        "within 24 hours", "act now", "final warning"
    ]
    if any(word in text for word in urgency_keywords):
        score -= 10
        feature_scores["urgency"] = 1
        red_flags.append("High-pressure / urgency language detected.")

    # too-good-to-be-true reward
    reward_keywords = [
        "congratulations", "you have won", "winner",
        "prize", "lottery", "reward", "gift card"
    ]
    if any(word in text for word in reward_keywords):
        score -= 10
        feature_scores["reward_bait"] = 1
        red_flags.append("“Too good to be true” reward language detected.")

    # fear / threat
    fear_keywords = [
        "legal action", "lawsuit", "police", "arrested", "fine",
        "suspended", "terminated", "account will be closed"
    ]
    if any(word in text for word in fear_keywords):
        score -= 10
        feature_scores["fear_threat"] = 1
        red_flags.append("Threat / fear-based wording detected.")

    # sensitive info requests
    sensitive_keywords = [
        "otp", "one-time password", "cvv", "card number",
        "bank details", "password", "pin"
    ]
    if any(word in text for word in sensitive_keywords):
        score -= 20
        feature_scores["sensitive_request"] = 1
        red_flags.append("Asks for sensitive details (OTP, CVV, bank, etc.).")

    # links & URL shorteners
    if "http://" in text or "https://" in text:
        score -= 10
        feature_scores["link_risk"] += 1
        red_flags.append("Contains clickable links – verify URLs carefully.")

    if "bit.ly" in text or "tinyurl" in text or "shorturl" in text:
        score -= 10
        feature_scores["link_risk"] += 1
        red_flags.append("Uses URL shorteners – common in phishing campaigns.")

    # generic greeting + account combo
    if "dear customer" in text and "your account" in text:
        score -= 5
        red_flags.append("Generic greeting + account warning combination detected.")

    # clamp
    score = max(0, min(100, score))

    if score < 30:
        label = "Highly Suspicious 🚨"
        msg = "This message is screaming phishing. Do NOT click or reply."
    elif score < 60:
        label = "Possibly Malicious ⚠️"
        msg = "This looks sketchy in several places. Double-check sender and URLs."
    elif score < 80:
        label = "Mixed Signals 🤔"
        msg = "Some minor red flags. Verify from official sources if unsure."
    else:
        label = "Low Risk 🕊️"
        msg = "No major phishing patterns detected, but stay cautious as always."

    if not red_flags:
        red_flags.append("No obvious phishing patterns detected – but this is a basic text check only.")

    return {
        "score": score,
        "label": label,
        "message": msg,
        "red_flags": red_flags,
        "feature_scores": feature_scores
    }


# ---------- DIGITAL FOOTPRINT ESTIMATOR (multi-dimension) ---------- #
def evaluate_footprint(form_data):
    dims = {
        "account_surface": 60,
        "identity_exposure": 60,
        "legacy_risk": 60,
        "contact_surface": 60
    }

    social = form_data.get("social_accounts")
    public = form_data.get("public_profiles")
    old_accounts = form_data.get("old_accounts")
    phone_shared = form_data.get("phone_shared")
    email_used = form_data.get("email_used")

    # account surface
    if social == "few":
        dims["account_surface"] += 5
    elif social == "medium":
        dims["account_surface"] += 0
    elif social == "many":
        dims["account_surface"] -= 15

    # profile visibility -> identity exposure
    if public == "all_public":
        dims["identity_exposure"] -= 20
    elif public == "mixed":
        dims["identity_exposure"] -= 5
    elif public == "mostly_private":
        dims["identity_exposure"] += 10

    # legacy accounts
    if old_accounts == "yes":
        dims["legacy_risk"] -= 20
    elif old_accounts == "no":
        dims["legacy_risk"] += 10

    # phone number sharing -> contact surface
    if phone_shared == "everywhere":
        dims["contact_surface"] -= 20
    elif phone_shared == "sometimes":
        dims["contact_surface"] -= 5
    elif phone_shared == "rarely":
        dims["contact_surface"] += 5

    # email strategy
    if email_used == "one_for_everything":
        dims["identity_exposure"] -= 10
    elif email_used == "separate_for_important":
        dims["identity_exposure"] += 10
    elif email_used == "spam_email":
        dims["account_surface"] += 5

    # clamp
    for k in dims:
        dims[k] = max(0, min(100, dims[k]))

    # higher dims = safer, so overall "safety score"
    score = round(sum(dims.values()) / len(dims))

    if score < 30:
        label = "Very Exposed 🌐🔥"
        message = "Your footprint is huge and easy to track / exploit."
    elif score < 60:
        label = "Moderately Exposed 📡"
        message = "Several parts of your online presence are too open. Time to clean up."
    elif score < 80:
        label = "Relatively Controlled 🧊"
        message = "You manage your presence decently. A few privacy tweaks will help."
    else:
        label = "Well-Managed Footprint 🕶️"
        message = "You keep your exposure low and intentional. Nice work."

    notes = []
    if social == "many":
        notes.append("Reduce unused accounts and regularly review what you still need.")
    if public == "all_public":
        notes.append("Switch some social profiles to private or limit visibility.")
    if old_accounts == "yes":
        notes.append("Find and close old accounts, especially those using old passwords.")
    if phone_shared == "everywhere":
        notes.append("Avoid giving your number to every app/site – use selectively.")
    if email_used == "one_for_everything":
        notes.append("Create a separate email for banking / important services.")

    if not notes:
        notes.append("Your footprint looks well-managed. Keep reviewing privacy settings regularly.")

    return {
        "score": score,
        "label": label,
        "message": message,
        "notes": notes,
        "dimensions": dims
    }


# ---------- ROUTES ---------- #
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/password", methods=["GET", "POST"])
def password_page():
    result = None
    if request.method == "POST":
        pwd = request.form.get("password", "")
        result = evaluate_password(pwd)
    return render_template("password.html", result=result)


@app.route("/behaviour", methods=["GET", "POST"])
def behaviour_page():
    result = None
    if request.method == "POST":
        result = evaluate_behaviour(request.form)
    return render_template("behaviour.html", result=result)


@app.route("/crypto", methods=["GET", "POST"])
def crypto_page():
    crypto_result = None
    if request.method == "POST":
        mode = request.form.get("mode", "encrypt")
        text = request.form.get("text", "")
        shift = request.form.get("shift", "0")

        output = caesar_cipher(text, shift, mode)
        crypto_result = {
            "input_text": text,
            "output_text": output,
            "shift": shift,
            "mode": mode,
        }

    return render_template("crypto.html", crypto_result=crypto_result)


@app.route("/phishing", methods=["GET", "POST"])
def phishing_page():
    analysis = None
    if request.method == "POST":
        msg = request.form.get("message", "")
        analysis = analyze_phishing(msg)
    return render_template("phishing.html", analysis=analysis)


@app.route("/footprint", methods=["GET", "POST"])
def footprint_page():
    result = None
    if request.method == "POST":
        result = evaluate_footprint(request.form)
    return render_template("footprint.html", result=result)



@app.route("/result")
def result_page():
    return render_template("result.html")


if __name__ == "__main__":
    app.run(debug=True)
