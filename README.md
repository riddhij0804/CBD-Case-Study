
# ArtChain — Blockchain Art Registry (Flask)

A lightweight Flask web application that demonstrates secure ownership tracking, provenance, and transfer mechanisms for artworks using a custom on-site blockchain.

Features
- Custom `Blockchain` with proof-of-work (configurable difficulty)
- Register artworks (generates a SHA-256 certificate ID)
- Transfer ownership with cryptographic signature verification
- Full provenance / transaction history per artwork
- Blockchain explorer showing block details and integrity validation
- Responsive Bootstrap-based UI with image support

Run
1. Create and activate a Python virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

2. Open http://127.0.0.1:8000 in your browser (or set `PORT` env var)

Notes
- This project is intended for educational and demonstration purposes to explain blockchain concepts such as immutability, provenance, and cryptographic authorization.
- Artwork image files are stored locally under `static/uploads/` and referenced by content hash (the certificate ID). Do not use this storage approach in production without proper security and storage hardening.
- For production use, private keys should never be submitted to the server. The app includes an option to sign on-server for convenience; replace this with client-side signing or wallet integration for real deployments.
