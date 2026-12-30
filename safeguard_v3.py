import phonenumbers
from phonenumbers import geocoder, carrier, timezone, number_type
import requests
import urllib.parse
import hashlib
import os
import re
from datetime import datetime

def banner():
    print("\n" + "="*60)
    print("   SAFEGUARD OSINT & PUBLIC CYBER DEFENSE SUITE v3.0")
    print("   Developed by Nazmul | One-for-All Digital Protection")
    print("="*60)

def save_report(title, content):
    choice = input("\n[?] Save this report to a text file? (y/n): ").strip().lower()
    if choice == 'y':
        filename = f"SafeGuard_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"=== {title} ===\nGenerated: {datetime.now()}\n\n{content}\n")
        print(f"[+] Report saved: {filename}")

def analyze_url_logic(url):
    if not url.startswith(("http://", "https://")):
        url = "http://" + url
    parsed = urllib.parse.urlparse(url)
    domain = parsed.netloc.lower()
    warnings = []

    if parsed.scheme != "https":
        warnings.append("Unencrypted HTTP connection (Not HTTPS)")
    if "@" in url:
        warnings.append("Contains '@' symbol (Phishing redirect trick)")
    if domain.count("-") >= 3 or domain.count(".") >= 4:
        warnings.append("Suspicious domain structure (Too many hyphens/subdomains)")

    keywords = ["bkash", "nagad", "rocket", "bank", "login", "verify", "free", "bonus", "gift", "nid", "police"]
    for word in keywords:
        if word in domain and not domain.endswith((".gov.bd", ".com.bd")):
            warnings.append(f"Sensitive keyword '{word}' detected in unofficial domain!")

    try:
        resp = requests.get(url, timeout=5, allow_redirects=True)
        status = f"Online (HTTP {resp.status_code})"
        if resp.url != url:
            warnings.append(f"Redirects to: {resp.url}")
    except Exception:
        status = "Offline or blocked by server"

    verdict = "SAFE / LOW RISK" if not warnings else "DANGER / POTENTIAL PHISHING"
    res = f"Target URL: {url}\nStatus: {status}\nSecurity Verdict: {verdict}"
    if warnings:
        res += "\nWarnings:\n - " + "\n - ".join(warnings)
    return res

def phone_sim_analyzer():
    print("\n--- [1] SIM / eSIM Network & Scam Risk Analyzer ---")
    num = input("Enter number with country code (e.g., +8801700000000): ").strip()
    try:
        parsed = phonenumbers.parse(num)
        if not phonenumbers.is_valid_number(parsed):
            print("[-] WARNING: Invalid or fake phone number!")
            return
        country = geocoder.description_for_number(parsed, "en")
        op = carrier.name_for_number(parsed, "en") or "Unknown / Virtual Operator"
        tz = ", ".join(timezone.time_zones_for_number(parsed))
        ntype = number_type(parsed)

        if ntype == phonenumbers.PhoneNumberType.MOBILE:
            sim_cat = "Physical SIM / eSIM (Standard Cellular Network)"
            risk = "LOW (Registered Telecom Network)"
        elif ntype == phonenumbers.PhoneNumberType.VOIP:
            sim_cat = "VoIP / Internet Virtual Number (Non-SIM)"
            risk = "HIGH (Frequently used by anonymous scammers)"
        else:
            sim_cat = "Fixed Line / Toll-Free / Other"
            risk = "MEDIUM (Verify caller identity)"

        res = (
            f"Phone Number: {num}\n"
            f"Country/Region: {country}\n"
            f"Telecom Operator: {op}\n"
            f"Network Type: {sim_cat}\n"
            f"Time Zone: {tz}\n"
            f"Scam Risk Assessment: {risk}\n\n"
            f"[Legal Note on SIM Age & Owner Criminal Record]:\n"
            f"Public tools cannot legally access SIM registration dates or NID criminal records.\n"
            f"For threats or scams, file a GD at your local police station or contact\n"
            f"Police Cyber Support (+8801320000888) for official tracking."
        )
        print("\n" + res)
        save_report("SIM & Number Analysis", res)
    except Exception as e:
        print(f"[!] Error: {e}")

def qr_scanner():
    print("\n--- [2] QR Code Safety Scanner ---")
    img_path = input("Enter QR image path (e.g., /sdcard/Download/qr.png): ").strip()
    if not os.path.exists(img_path):
        print("[-] Image file not found! Check the path and try again.")
        return
    try:
        from PIL import Image
        from pyzbar.pyzbar import decode
        decoded_objs = decode(Image.open(img_path))
        if not decoded_objs:
            print("[-] No readable QR code found in this image.")
            return
        for obj in decoded_objs:
            data = obj.data.decode("utf-8")
            print(f"\n[+] Decoded QR Content: {data}")
            if data.startswith(("http://", "https://", "www.")):
                print("[*] URL detected inside QR! Running phishing scan...")
                scan_res = analyze_url_logic(data)
                print("\n" + scan_res)
                save_report("QR Code Link Scan", f"QR Data: {data}\n\n{scan_res}")
            else:
                print("[+] Plain text/data QR code (No web link detected).")
                save_report("QR Code Data Scan", f"QR Content:\n{data}")
    except Exception as e:
        print(f"[!] Error scanning QR: {e}")

def file_hash_checker():
    print("\n--- [3] File Integrity & Malware Hash Checker ---")
    filepath = input("Enter file path to check (e.g., /sdcard/Download/app.apk): ").strip()
    if not os.path.isfile(filepath):
        print("[-] File not found! Please check the exact file path.")
        return
    try:
        sha256_hash = hashlib.sha256()
        md5_hash = hashlib.md5()
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
                md5_hash.update(byte_block)

        size_kb = os.path.getsize(filepath) / 1024
        s256 = sha256_hash.hexdigest()
        md5 = md5_hash.hexdigest()
        vt_link = f"https://virustotal.com{s256}"

        res = (
            f"File Name: {os.path.basename(filepath)}\n"
            f"File Size: {size_kb:.2f} KB\n"
            f"MD5 Hash: {md5}\n"
            f"SHA-256 Fingerprint: {s256}\n"
            f"Verify with 70+ Antivirus Engines here:\n{vt_link}"
        )
        print("\n" + res)
        save_report("File Hash Verification", res)
    except Exception as e:
        print(f"[!] Error reading file: {e}")

def link_scanner():
    print("\n--- [4] Phishing & Suspicious Link Scanner ---")
    url = input("Paste suspicious URL: ").strip()
    res = analyze_url_logic(url)
    print("\n" + res)
    save_report("Phishing Link Scan", res)

def password_checker():
    print("\n--- [5] Password Strength & Crack-Time Auditor ---")
    pwd = input("Enter password to test: ")
    score = 0
    tips = []
    if len(pwd) >= 12: score += 2
    elif len(pwd) >= 8: score += 1
    else: tips.append("Use at least 12 characters.")

    if re.search(r"[A-Z]", pwd): score += 1
    else: tips.append("Add uppercase letters (A-Z).")
    if re.search(r"[a-z]", pwd): score += 1
    else: tips.append("Add lowercase letters (a-z).")
    if re.search(r"\d", pwd): score += 1
    else: tips.append("Add numbers (0-9).")
    if re.search(r"[!@#$%^&*(),.?\":{}|<>]", pwd): score += 1
    else: tips.append("Add special symbols (!@#$%).")

    levels = {0: "VERY WEAK", 1: "VERY WEAK", 2: "WEAK", 3: "MODERATE", 4: "GOOD", 5: "STRONG", 6: "VERY STRONG"}
    print(f"\n[+] Security Rating: {levels[score]} ({score}/6)")
    if tips:
        print("[!] Recommendations:")
        for t in tips:
            print(f" - {t}")

def emergency_kill_switch():
    print("\n" + "!"*60)
    print("   EMERGENCY CYBER ATTACK RESPONSE (FIRST 60 SECONDS)")
    print("!"*60)
    guide = """
[STEP 1: INSTANTLY CUT OFF THE ATTACKER (0-15 Seconds)]
- Turn ON 'Airplane Mode' or turn OFF Mobile Data & Wi-Fi immediately.
- Do NOT factory reset yet if you need digital evidence for police.

[STEP 2: LOCK FINANCIAL & MOBILE BANKING ACCOUNTS (15-45 Seconds)]
- Call Mobile Banking Helpline from another phone to freeze account:
  * bKash: 16247 | Nagad: 16167 | Rocket / DBBL: 16216
- Call SIM Operator (121) to block unauthorized SIM replacement.

[STEP 3: RECOVER & SECURE ACCOUNTS (Using a Clean Device)]
- Change Gmail, Facebook & Banking passwords from a DIFFERENT safe phone.
- Log out of all active sessions and enable Authenticator App 2FA.

[STEP 4: REMOVE MALICIOUS APPS]
- Uninstall unknown APKs and revoke unknown Device Admin permissions.

[STEP 5: OFFICIAL EMERGENCY HELPLINES (BANGLADESH)]
- National Emergency Service: 999
- Police Cyber Support (24/7): +8801320000888
- BTRC Telecom Complaint: 100
- BGD e-GOV CIRT: +880255006868
"""
    print(guide)
    save_report("Emergency Cyber Defense Action Plan", guide)

while True:
    banner()
    print("1. SIM / eSIM Network & Scam Risk Analyzer (+ Legal Info)")
    print("2. QR Code Safety Scanner (Detect Hidden Phishing Links)")
    print("3. File Malware Hash Checker (SHA-256 & VirusTotal Check)")
    print("4. Phishing & Suspicious Link Scanner")
    print("5. Password Strength Auditor")
    print("6. [EMERGENCY] Instant Cyber Attack Kill-Switch & Helplines")
    print("0. Exit Suite")

    choice = input("\nSelect an option (0-6): ").strip()
    if choice == '1': phone_sim_analyzer()
    elif choice == '2': qr_scanner()
    elif choice == '3': file_hash_checker()
    elif choice == '4': link_scanner()
    elif choice == '5': password_checker()
    elif choice == '6': emergency_kill_switch()
    elif choice == '0':
        print("Stay protected! Exiting SafeGuard Suite...")
        break
    else:
        print("[!] Invalid option. Please enter 0 to 6.")
