import os
from dotenv import load_dotenv
from groq import Groq
from colorama import init, Fore, Style

# Initialize colorama for colored terminal output
init(autoreset=True)

# ── Load API key from .env ──────────────────────────────────────────
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    print("❌ GROQ_API_KEY not found in .env file!")
    exit(1)

# ── Connect to Groq ─────────────────────────────────────────────────
client = Groq(api_key=api_key)
MODEL = "llama-3.1-8b-instant"   # Free, fast, very capable model on Groq

# ── Vulnerable code examples ────────────────────────────────────────
vulnerable_code_1 = '''
def get_user(username):
    query = "SELECT * FROM users WHERE username = '" + username + "'"
    cursor.execute(query)
    return cursor.fetchone()
'''

vulnerable_code_2 = '''
DATABASE_PASSWORD = "supersecret123"
API_KEY = "sk-1234567890abcdef"
'''

vulnerable_code_3 = '''
import hashlib
def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()
'''

# ── Security prompt ──────────────────────────────────────────────────
# We tell the AI exactly what format to respond in so we can
# parse and colorize it reliably.
SECURITY_PROMPT = """
You are an expert security engineer. Analyze the Python code below for security vulnerabilities.

For each vulnerability found, respond using EXACTLY this format (including the --- separators):

---
SEVERITY: [CRITICAL/HIGH/MEDIUM/LOW]
TYPE: [Vulnerability Name]
DESCRIPTION: [One sentence explaining the issue]
IMPACT: [One sentence on potential damage]
FIX:
[Short corrected code snippet]
---

Only include real vulnerabilities. Be concise. Do not add any extra commentary outside the --- blocks.

Code to analyze:
{code}
"""

# ── Color function ───────────────────────────────────────────────────
def colorize_output(text):
    """Replace plain severity labels with colored versions."""
    text = text.replace(
        "SEVERITY: CRITICAL",
        f"SEVERITY: {Fore.RED}{Style.BRIGHT}CRITICAL{Style.RESET_ALL}"
    )
    text = text.replace(
        "SEVERITY: HIGH",
        f"SEVERITY: {Fore.YELLOW}{Style.BRIGHT}HIGH{Style.RESET_ALL}"
    )
    text = text.replace(
        "SEVERITY: MEDIUM",
        f"SEVERITY: {Fore.BLUE}MEDIUM{Style.RESET_ALL}"
    )
    text = text.replace(
        "SEVERITY: LOW",
        f"SEVERITY: {Fore.GREEN}LOW{Style.RESET_ALL}"
    )
    return text

# ── Core scan function ───────────────────────────────────────────────
def scan_code(code_snippet, label):
    """Send code to Groq and print colorized results."""
    print(f"\n{'='*55}")
    print(f"🔍  Scanning: {label}")
    print('='*55)

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": SECURITY_PROMPT.format(code=code_snippet)
            }
        ],
        temperature=0.2,   # Low temperature = more consistent, focused output
    )

    raw_output = response.choices[0].message.content
    print(colorize_output(raw_output))

# ── Scan a real file ─────────────────────────────────────────────────
def scan_file(filepath):
    """Read a .py file from disk and scan it."""
    if not os.path.exists(filepath):
        print(f"❌  File not found: {filepath}")
        return
    if not filepath.endswith(".py"):
        print(f"⚠️   Only .py files are supported.")
        return

    with open(filepath, "r") as f:
        code = f.read()

    scan_code(code, filepath)

# ── Main ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys

    print(f"\n{Fore.CYAN}{Style.BRIGHT}🛡️  AI Security Scanner — Powered by Groq{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Model: {MODEL}{Style.RESET_ALL}")

    # If a file path is passed as argument, scan that file
    # Otherwise, run the built-in vulnerability demos
    if len(sys.argv) > 1:
        scan_file(sys.argv[1])
    else:
        print("\n📋 Running built-in vulnerability demos...\n")
        scan_code(vulnerable_code_1, "SQL Injection")
        scan_code(vulnerable_code_2, "Hardcoded Credentials")
        scan_code(vulnerable_code_3, "Weak Cryptography (MD5)")

    print(f"\n{Fore.GREEN}✅  Scan complete!{Style.RESET_ALL}\n")