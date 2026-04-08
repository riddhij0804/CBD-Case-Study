
# ArtChain — Simple Blockchain Art Marketplace (Flask)

This Flask application simulates an NFT-style art marketplace using a simple custom blockchain (no external blockchains, no Web3).

Features
- Custom `Blockchain` with proof-of-work (difficulty 3)
- Register artworks (creates a certificate ID = artwork hash)
- Transfer ownership (each transfer is a new block)
- Provenance / transaction history per artwork
- Blockchain explorer showing raw blocks
- Modern Bootstrap-based UI and simple animations

Run
1. Create and activate a Python virtualenv

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

2. Open http://127.0.0.1:5000 in your browser

Notes
- This project is educational. It demonstrates immutability, provenance, and ownership tracking with a simplified blockchain model.
- Artwork files are not stored; instead, metadata and a generated hash represent the digital asset (simulating decentralized storage).
