# ⛏️ RPOW2 Auto Miner

> Terminal-based miner for [rpow2.com](https://rpow2.com) — a modern tribute to Hal Finney's original RPOW (2004).

RPOW2 is a proof-of-work token system inspired by Hal Finney's Reusable Proofs of Work. This script automates the mining process from your terminal — no browser needed.

## ✨ Features

- 🔐 **Magic link login** — no private key/password needed
- ⛏️ **Auto mining loop** — mines challenges continuously
- 📊 **Live progress** — hash rate, elapsed time, balance tracking
- 💾 **Session persistence** — saves login cookies to disk
- 🔄 **Auto-retry** — handles network errors gracefully
- ⏹️ **Graceful stop** — Ctrl+C to stop safely

---

## 📋 Tutorial Lengkap (Step-by-Step)

### Step 1: Clone Repo

```bash
git clone https://github.com/ulsreall/rpow2-miner.git
cd rpow2-miner
```

### Step 2: Install Dependency

```bash
pip install requests
```

> Script cuma butuh 1 library: `requests`. Python 3.7+ udah include `hashlib` bawaan.

### Step 3: Jalankan Script

```bash
python3 rpow2_miner.py
```

Lo bakal lihat menu interaktif:

```
  ____  ____  ___ _   _ _____     __  __ _   _ _  _____ ___
 |  _ \|  _ \|_ _| \ | |_ _\ \   / / | | | | | ||_   _| __|
 | |_) | |_) || ||  \| || | \ \ / /  | | |_| | |__ | | | _|
 |  _ <|  __/ | || |\  || |  \ V /   | |  _  | '__|| | | |___
 |_| \_\_|   |___|_| \_|___|  \_/    |_|_| |_|_|   |_| |_____|

  Status: ❌ Not logged in

  1. 📧 Login (magic link)
  2. ⛏️  Start mining
  3. 💰 Check balance
  4. 🚪 Exit

  Pilih [1-4]: _
```

### Step 4: Login (Pilih 1)

```
  Pilih [1-4]: 1

📧 Email: kamu@email.com
📤 Requesting magic link ke kamu@email.com...
✅ Magic link dikirim! Cek email (termasuk folder Spam).
⏰ Link expired dalam 15 menit.
```

**Yang harus dilakukan:**
1. Buka email lo (Gmail, Yahoo, dll)
2. Cek inbox dari **rpow2.com**
3. Kalau gak ada, cek folder **Spam/Junk**
4. Klik link verify di email, atau copy URL-nya

```
🔗 Paste link verify atau token: https://api.rpow2.com/auth/verify?token=xxxxx
🔐 Verifying...
✅ Login berhasil!
   📧 kamu@email.com
   💰 Balance: 0 RPOW
```

> Session lo disimpan otomatis di file `.rpow2_session`. Jadi kalau lo close script dan buka lagi, gak perlu login ulang!

### Step 5: Mulai Mining (Pilih 2)

```
  Pilih [1-4]: 2

════════════════════════════════════════════════════════════
  ⛏️  RPOW2 AUTO MINER
  📧 kamu@email.com
  💰 Balance: 0 RPOW
  ⏹️  Tekan Ctrl+C untuk stop
════════════════════════════════════════════════════════════

  🎯 Difficulty: 20 trailing zero bits
  ⛏️     1,234,567 hashes |    523.4 KH/s | 00:00:02

  ✅ SOLUTION FOUND!
  🔑 Nonce : 8847293
  🔒 Hash  : 00000000a3b2c1d4e5f6...
  ⏱️  Time  : 00:00:03
  ⚡ Rate  : 512.3 KH/s
  📤 Submitting...
  💰 MINTED! Token: abc123-def456
  🏦 Balance: 1 RPOW
  📊 Mined this run: 1

────────────────────────────────────
  🎯 Difficulty: 20 trailing zero bits
  ⛏️       892,341 hashes |    530.1 KH/s | 00:00:01
  ...
```

Mining jalan terus otomatis! Setiap kali solved, balance nambah +1 RPOW.

### Step 6: Stop Mining

Tekan **Ctrl+C** kapan aja:

```
^C
🛑 Mining stopped. Mined 15 token(s) this session.
```

### Cek Balance Kapan Aja

```bash
python3 rpow2_miner.py --balance
```

```
┌──────────────────────────────────┐
│  💰 RPOW2 Wallet                 │
├──────────────────────────────────┤
│  📧 kamu@email.com               │
│  ⛏️  Minted  : 15                 │
│  📤 Sent    : 0                  │
│  📥 Received: 0                  │
│  💰 Balance : 15                 │
└──────────────────────────────────┘
```

---

## 🖥️ Tips: Mining di Background (Server/VPS)

Kalau lo mau mining terus tanpa buka terminal:

### Pakai tmux
```bash
# Buat session baru
tmux new -s mining

# Jalankan miner
python3 rpow2_miner.py --mine

# Detach (keluar tanpa stop): tekan Ctrl+B, lalu D

# Balik ke session mining:
tmux attach -t mining
```

### Pakai screen
```bash
# Buat session baru
screen -S mining

# Jalankan miner
python3 rpow2_miner.py --mine

# Detach: tekan Ctrl+A, lalu D

# Balik ke session mining:
screen -r mining
```

---

## 📖 Usage (Ringkasan)

| Command | Fungsi |
|---------|--------|
| `python3 rpow2_miner.py` | Menu interaktif (login/mine/balance) |
| `python3 rpow2_miner.py --mine` | Langsung mining (harus udah login) |
| `python3 rpow2_miner.py --login` | Login aja |
| `python3 rpow2_miner.py --balance` | Cek balance aja |

---

## 🔧 Cara Kerja

1. **Login** — masukin email, terima magic link, paste URL verify
2. **Get Challenge** — minta challenge SHA256 proof-of-work dari server
3. **Mine** — brute-force nonce sampai hash punya cukup trailing zero bits
4. **Submit** — kirim solution ke server, dapat RPOW token
5. **Repeat** — otomatis ulang terus

Mining algorithm:
```
SHA256(nonce_prefix + nonce_bytes_little_endian_8)
```
Solution valid kalau hash punya `>= difficulty_bits` trailing zero bits.

---

## 🏛️ About RPOW

Hal Finney published RPOW (Reusable Proofs of Work) in 2004 as the first cryptographic money based on proof-of-work. Bitcoin came four years later in 2008/2009. Finney received the first-ever Bitcoin transaction from Satoshi Nakamoto in January 2009.

rpow2.com is a modern tribute — Ed25519 signatures, magic-link auth, Postgres ledger. Still centralized. Still no supply cap. Faithful by design.

- [Finney's original announcement](https://nakamotoinstitute.org/finney/rpow/)
- [rpow2.com](https://rpow2.com)

---

## ⚠️ Disclaimer

This is an educational/hobby project. RPOW tokens have no monetary value. Use at your own risk.

## 📄 License

MIT
