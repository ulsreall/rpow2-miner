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

## 🚀 Quick Start

```bash
# 1. Install dependency
pip install requests

# 2. Run the miner
python3 rpow2_miner.py
```

## 📖 Usage

### Interactive Mode (default)
```bash
python3 rpow2_miner.py
```
Shows a menu: Login → Mine → Check balance → Exit.

### Direct Mining
```bash
python3 rpow2_miner.py --mine
```
Starts mining immediately (requires a saved session from a previous login).

### Login Only
```bash
python3 rpow2_miner.py --login
```

### Check Balance
```bash
python3 rpow2_miner.py --balance
```

## 🔧 How It Works

1. **Login** — enter your email, receive a magic link, paste the verify URL
2. **Get Challenge** — requests a SHA256 proof-of-work challenge from the server
3. **Mine** — brute-forces nonces until the hash has enough trailing zero bits
4. **Submit** — sends the solution back to mint RPOW tokens
5. **Repeat** — loops automatically

The mining algorithm:
```
SHA256(nonce_prefix + nonce_LE_8bytes)
```
where the solution requires `>= difficulty_bits` trailing zero bits in the hash.

## 💡 Tips

- Run in **tmux/screen** for persistence:
  ```bash
  tmux new -s mining
  python3 rpow2_miner.py --mine
  # Ctrl+B, D to detach | tmux attach -t mining to return
  ```
- **Multiple sessions** can run in parallel with different logins
- Session cookies are saved in `.rpow2_session` (git-ignored)
- The native Python miner is faster than the browser WebAssembly miner

## 🏛️ About RPOW

Hal Finney published RPOW (Reusable Proofs of Work) in 2004 as the first cryptographic money based on proof-of-work. Bitcoin came four years later in 2008/2009. Finney received the first-ever Bitcoin transaction from Satoshi Nakamoto in January 2009.

rpow2.com is a modern tribute — Ed25519 signatures, magic-link auth, Postgres ledger. Still centralized. Still no supply cap. Faithful by design.

- [Finney's original announcement](https://nakamotoinstitute.org/finney/rpow/)
- [rpow2.com](https://rpow2.com)

## ⚠️ Disclaimer

This is an educational/hobby project. RPOW tokens have no monetary value. Use at your own risk.

## 📄 License

MIT
