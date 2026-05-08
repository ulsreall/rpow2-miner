#!/usr/bin/env python3
"""
RPOW2 Auto Miner — Terminal Edition
A modern tribute to Hal Finney's RPOW (Reusable Proofs of Work)

Usage:
  python3 rpow2_miner.py          # Interactive mode (login + mine)
  python3 rpow2_miner.py --mine   # Direct mining (if session cookie exists)

Requirements: pip install requests
"""

import hashlib
import sys
import time
import json
import argparse

try:
    import requests
except ImportError:
    print("❌ 'requests' not installed. Run: pip install requests")
    sys.exit(1)

# ──────────────────────────────────────────────
#  CONFIG
# ──────────────────────────────────────────────

API = "https://api.rpow2.com"
COOKIE_FILE = ".rpow2_session"
PROGRESS_INTERVAL = 0.25  # seconds between progress updates

# ──────────────────────────────────────────────
#  SESSION MANAGEMENT
# ──────────────────────────────────────────────

session = requests.Session()
session.headers.update({
    "User-Agent": "rpow2-miner/1.0 (terminal)",
    "Accept": "application/json",
})


def load_cookies():
    """Load saved session cookies from disk."""
    try:
        with open(COOKIE_FILE, "r") as f:
            cookies = json.load(f)
            for name, value in cookies.items():
                session.cookies.set(name, value, domain=".rpow2.com")
        return True
    except (FileNotFoundError, json.JSONDecodeError):
        return False


def save_cookies():
    """Save session cookies to disk for persistence."""
    cookies = {c.name: c.value for c in session.cookies}
    with open(COOKIE_FILE, "w") as f:
        json.dump(cookies, f)


def check_login():
    """Check if we have a valid session."""
    try:
        r = session.get(f"{API}/me", timeout=10)
        if r.status_code == 200:
            return r.json()
    except requests.RequestException:
        pass
    return None


# ──────────────────────────────────────────────
#  AUTH
# ──────────────────────────────────────────────

def login():
    """Interactive login via magic link."""
    print()
    email = input("📧 Email: ").strip()
    if not email:
        print("❌ Email kosong!")
        return False

    print(f"📤 Requesting magic link ke {email}...")
    try:
        r = session.post(f"{API}/auth/request", json={"email": email}, timeout=15)
    except requests.RequestException as e:
        print(f"❌ Gagal request: {e}")
        return False

    if r.status_code not in (200, 204):
        try:
            msg = r.json().get("message", r.text)
        except Exception:
            msg = r.text
        print(f"❌ Error ({r.status_code}): {msg}")
        return False

    print("✅ Magic link dikirim! Cek email (termasuk folder Spam).")
    print("⏰ Link expired dalam 15 menit.\n")

    token_input = input("🔗 Paste link verify atau token: ").strip()
    if not token_input:
        print("❌ Tidak ada token!")
        return False

    # Extract token from full URL
    if "token=" in token_input:
        token_input = token_input.split("token=")[1].split("&")[0]

    print("🔐 Verifying...")
    try:
        r = session.get(
            f"{API}/auth/verify?token={token_input}",
            allow_redirects=True,
            timeout=15,
        )
    except requests.RequestException as e:
        print(f"❌ Gagal verify: {e}")
        return False

    # Verify we're actually logged in
    me = check_login()
    if me:
        save_cookies()
        print(f"✅ Login berhasil!")
        print(f"   📧 {me['email']}")
        print(f"   💰 Balance: {me['balance']} RPOW")
        return True

    print("❌ Login gagal — cookie tidak tersimpan.")
    return False


# ──────────────────────────────────────────────
#  MINING CORE
# ──────────────────────────────────────────────

def count_trailing_zero_bits(data: bytes) -> int:
    """Count trailing zero bits in a byte array.
    
    This is the core PoW check: we need a SHA256 hash whose
    last N bits are all zero (where N = difficulty_bits).
    """
    bits = 0
    for i in range(len(data) - 1, -1, -1):
        b = data[i]
        if b == 0:
            bits += 8
            continue
        c = 0
        while not (b & (1 << c)):
            c += 1
        return bits + c
    return bits


def mine_challenge(nonce_prefix_hex: str, difficulty_bits: int):
    """Mine a single challenge by brute-forcing nonces.
    
    Algorithm:
    1. Concatenate nonce_prefix (from server) + nonce (8 bytes LE)
    2. SHA256 the result
    3. Check if trailing zero bits >= difficulty
    4. If found, return the nonce
    
    Uses hashlib (OpenSSL) which is faster than the WebAssembly
    SHA256 used in the browser miner.
    """
    nonce_prefix = bytes.fromhex(nonce_prefix_hex)
    nonce = 0
    start = time.time()
    last_report = start
    hashes = 0

    while True:
        nonce_bytes = nonce.to_bytes(8, "little")
        msg = nonce_prefix + nonce_bytes
        h = hashlib.sha256(msg).digest()
        hashes += 1

        if count_trailing_zero_bits(h) >= difficulty_bits:
            elapsed = time.time() - start
            return {
                "nonce": str(nonce),
                "hash": h.hex(),
                "hashes": hashes,
                "elapsed": elapsed,
                "rate": hashes / elapsed if elapsed > 0 else 0,
            }

        nonce += 1

        # Progress update
        now = time.time()
        if now - last_report > PROGRESS_INTERVAL:
            elapsed = now - start
            rate = hashes / elapsed if elapsed > 0 else 0
            _print_progress(hashes, rate, elapsed)
            last_report = now


def _print_progress(hashes: int, rate: float, elapsed: float):
    """Print mining progress to stderr."""
    if rate >= 1_000_000:
        rate_str = f"{rate / 1_000_000:.2f} MH/s"
    elif rate >= 1_000:
        rate_str = f"{rate / 1_000:.1f} KH/s"
    else:
        rate_str = f"{rate:.0f} H/s"

    elapsed_str = time.strftime("%H:%M:%S", time.gmtime(elapsed))
    sys.stderr.write(
        f"\r  ⛏️  {hashes:>12,} hashes | {rate_str:>12} | {elapsed_str}  "
    )
    sys.stderr.flush()


# ──────────────────────────────────────────────
#  MINING LOOP
# ──────────────────────────────────────────────

def run_mine_loop():
    """Main mining loop: get challenge → mine → submit → repeat."""
    me = check_login()
    if not me:
        print("❌ Belum login!")
        return

    print(f"\n{'═' * 56}")
    print(f"  ⛏️  RPOW2 AUTO MINER")
    print(f"  📧 {me['email']}")
    print(f"  💰 Balance: {me['balance']} RPOW")
    print(f"  ⏹️  Tekan Ctrl+C untuk stop")
    print(f"{'═' * 56}\n")

    mined = 0
    errors = 0

    while True:
        try:
            # 1. Get challenge
            r = session.post(f"{API}/challenge", timeout=15)
            if r.status_code != 200:
                print(f"  ❌ Challenge error: {r.text}")
                time.sleep(5)
                continue

            ch = r.json()
            challenge_id = ch["challenge_id"]
            nonce_prefix = ch["nonce_prefix"]
            difficulty = ch["difficulty_bits"]

            print(f"  🎯 Difficulty: {difficulty} trailing zero bits")

            # 2. Mine
            result = mine_challenge(nonce_prefix, difficulty)

            # 3. Print result
            rate = result["rate"]
            rate_str = (
                f"{rate / 1_000_000:.2f} MH/s" if rate >= 1_000_000
                else f"{rate / 1_000:.1f} KH/s"
            )
            elapsed_str = time.strftime("%H:%M:%S", time.gmtime(result["elapsed"]))

            print(f"\n\n  ✅ SOLUTION FOUND!")
            print(f"  🔑 Nonce : {result['nonce']}")
            print(f"  🔒 Hash  : {result['hash'][:32]}...")
            print(f"  ⏱️  Time  : {elapsed_str}")
            print(f"  ⚡ Rate  : {rate_str}")

            # 4. Submit
            print(f"  📤 Submitting...")
            r = session.post(
                f"{API}/mint",
                json={
                    "challenge_id": challenge_id,
                    "solution_nonce": result["nonce"],
                },
                timeout=15,
            )

            if r.status_code == 200:
                mint_data = r.json()
                mined += 1
                errors = 0
                token_id = mint_data.get("token", {}).get("id", "?")

                # Refresh balance
                me = check_login()
                balance = me["balance"] if me else "?"

                print(f"  💰 MINTED! Token: {token_id}")
                print(f"  🏦 Balance: {balance} RPOW")
                print(f"  📊 Mined this run: {mined}")
            else:
                errors += 1
                try:
                    msg = r.json().get("message", r.text)
                except Exception:
                    msg = r.text
                print(f"  ❌ Submit error ({r.status_code}): {msg}")

                if errors >= 3:
                    print("  ⚠️  Too many errors — re-checking session...")
                    me = check_login()
                    if not me:
                        print("  ❌ Session expired! Please re-login.")
                        return

            print(f"\n{'─' * 40}")

        except KeyboardInterrupt:
            print(f"\n\n🛑 Mining stopped. Mined {mined} token(s) this session.")
            save_cookies()
            return
        except requests.RequestException as e:
            errors += 1
            print(f"\n  ⚠️  Network error: {e}")
            print(f"  🔄 Retrying in 5s...")
            time.sleep(5)
        except Exception as e:
            errors += 1
            print(f"\n  ⚠️  Error: {e}")
            print(f"  🔄 Retrying in 5s...")
            time.sleep(5)


# ──────────────────────────────────────────────
#  BALANCE / WALLET INFO
# ──────────────────────────────────────────────

def show_balance():
    """Display wallet balance and stats."""
    me = check_login()
    if not me:
        print("❌ Belum login!")
        return

    print(f"""
┌──────────────────────────────────┐
│  💰 RPOW2 Wallet                 │
├──────────────────────────────────┤
│  📧 {me['email']:<28} │
│  ⛏️  Minted  : {me['minted']:<20} │
│  📤 Sent    : {me['sent']:<20} │
│  📥 Received: {me['received']:<20} │
│  💰 Balance : {me['balance']:<20} │
└──────────────────────────────────┘
""")


# ──────────────────────────────────────────────
#  MAIN
# ──────────────────────────────────────────────

BANNER = r"""
  ____  ____  ___ _   _ _____     __  __ _   _ _  _____ ___
 |  _ \|  _ \|_ _| \ | |_ _\ \   / / | | | | | ||_   _| __|
 | |_) | |_) || ||  \| || | \ \ / /  | | |_| | |__ | | | _|
 |  _ <|  __/ | || |\  || |  \ V /   | |  _  | '__|| | | |___
 |_| \_\_|   |___|_| \_|___|  \_/    |_|_| |_|_|   |_| |_____|

  Terminal Miner — tribute to Hal Finney's RPOW (2004)
"""


def main():
    print(BANNER)

    parser = argparse.ArgumentParser(description="RPOW2 Auto Miner")
    parser.add_argument("--mine", action="store_true", help="Start mining immediately (skip menu)")
    parser.add_argument("--login", action="store_true", help="Login only")
    parser.add_argument("--balance", action="store_true", help="Show balance only")
    args = parser.parse_args()

    # Try loading saved cookies
    load_cookies()

    if args.balance:
        show_balance()
        return

    if args.login:
        login()
        return

    if args.mine:
        run_mine_loop()
        return

    # Interactive menu
    while True:
        me = check_login()
        status = f"✅ {me['email']} ({me['balance']} RPOW)" if me else "❌ Not logged in"
        print(f"\n  Status: {status}")
        print("""
  1. 📧 Login (magic link)
  2. ⛏️  Start mining
  3. 💰 Check balance
  4. 🚪 Exit
        """)

        choice = input("  Pilih [1-4]: ").strip()

        if choice == "1":
            login()
        elif choice == "2":
            run_mine_loop()
        elif choice == "3":
            show_balance()
        elif choice == "4" or choice == "":
            print("👋 Bye!")
            break
        else:
            print("  ❓ Pilihan tidak valid")


if __name__ == "__main__":
    main()
