# JIZJAZ-SOSGHOST 👻
### **Advanced Broken Social Media Link Hijacker (v2.7)**

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Type](https://img.shields.io/badge/tool-pentesting-red.svg)

**JIZJAZ-SOSGHOST** is an advanced penetration testing tool designed to identify **Broken Social Media Link Hijacking** vulnerabilities. This tool helps security researchers and bug bounty hunters find social media links on a target website that point to non-existent (404) or available accounts.

By identifying these "ghost" links, an attacker could register the available username and hijack the brand's identity. **JIZJAZ-SOSGHOST** automates this discovery process with high accuracy and stealth.

---

## 🚀 Key Features

*   **🕵️ Stealth Mode:** Mimics a real Google Chrome browser using advanced headers and `Referer` spoofing to bypass basic bot protection (especially on Facebook/Instagram).
*   **⏲️ Random Delay:** Implements a randomized delay (1.5s - 3.5s) between requests to prevent IP rate-limiting and stay under the radar.
*   **🔍 Deep Inspection (Soft 404 Detection):** Does not only rely on HTTP 404 status codes. It analyzes page titles, content keywords, and URL redirects to accurately detect deleted or missing accounts.
*   **🧹 Smart Filtering:** Automatically ignores "Share" buttons (sharer.php, intent/tweet), Numeric IDs (profile.php?id=...), and system links to reduce false positives.
*   **🎨 Professional UI:** Features a cool ASCII banner and color-coded output (Red for Vulnerable, Green for Alive, Yellow for Warnings).
*   **📱 Multi-Platform Support:** Supports Instagram, Facebook, GitHub, TikTok, LinkedIn, YouTube, Discord, and Telegram.

---

## 🛠️ Installation

1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/yourusername/jizjaz-sosghost.git
    cd jizjaz-sosghost
    ```

2.  **Install Dependencies:**
    ```bash
    pip install requests beautifulsoup4
    ```

---

## 📖 Usage

Run the tool by providing a target URL:

```bash
python jizjaz_sosghost.py -u https://example-target-blog.com
```

### **Example Output:**
```text
====================================================================================================
PLATFORM        | STATUS                                             | LINK TARGET
====================================================================================================
Instagram       | ALIVE (HTTP 200 & Verified)               | https://instagram.com/valid_user
Facebook        | VULNERABLE (Soft 404: 'content isn't available') | https://facebook.com/missing_user
====================================================================================================
```

---

## ⚠️ Disclaimer

This tool is created for **educational purposes** and **authorized penetration testing** only. The author is not responsible for any misuse or damage caused by this tool. Always obtain permission before testing any target.

---


**Created by ALIF-CYBERSEC** | Built for Security & Brand Protection 🛡️
