from flask import Flask, render_template, request, redirect, url_for, flash
from blockchain import Blockchain
from werkzeug.utils import secure_filename
import os
import hashlib
import base64
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.exceptions import InvalidSignature

app = Flask(__name__)
app.secret_key = os.urandom(24)

# upload config
UPLOAD_FOLDER = os.path.join('static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
ALLOWED_EXT = {'png', 'jpg', 'jpeg', 'gif'}

# single in-memory blockchain instance
chain = Blockchain(difficulty=3)


@app.route('/')
def home():
    # Landing homepage with optional featured artwork
    featured = None
    artworks = chain.get_latest_artworks()
    if artworks:
        featured = sorted(artworks, key=lambda x: x['index'], reverse=True)[0]
    return render_template('home.html', featured=featured)


@app.route('/market')
def market():
    artworks = chain.get_latest_artworks()
    return render_template('market.html', artworks=artworks)


@app.route('/add')
def add():
    return render_template('add.html')


@app.route('/register', methods=['POST'])
def register():
    title = request.form.get('title')
    artist = request.form.get('artist')
    owner = request.form.get('owner')
    description = request.form.get('description')
    if not (title and artist and owner):
        flash('Title, artist and owner are required', 'danger')
        return redirect(url_for('add'))
    # handle optional image upload
    file = request.files.get('image')
    image_filename = ''
    image_hash = ''
    if file and file.filename:
        filename = secure_filename(file.filename)
        ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
        if ext in ALLOWED_EXT:
            data = file.read()
            image_hash = hashlib.sha256(data).hexdigest()
            safe_name = f"{image_hash[:12]}_{filename}"
            path = os.path.join(UPLOAD_FOLDER, safe_name)
            with open(path, 'wb') as f:
                f.write(data)
            image_filename = safe_name
        else:
            flash('Unsupported image type', 'warning')

    # generate RSA keypair for owner and store public key on-chain
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    priv_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode()
    pub_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()

    block = chain.register_artwork(title, artist, owner, description, image_filename=image_filename, image_hash=image_hash, owner_public_key=pub_pem)
    # show private key to user once
    return render_template('registered.html', block=block, private_key=priv_pem, public_key=pub_pem)


@app.route('/artwork/<art_hash>')
def artwork(art_hash):
    history = chain.get_history(art_hash)
    if not history:
        flash('Artwork not found', 'warning')
        return redirect(url_for('home'))
    latest = history[-1]
    return render_template('artwork.html', artwork=latest, history=history)


@app.route('/transfer/<art_hash>', methods=['GET', 'POST'])
def transfer(art_hash):
    history = chain.get_history(art_hash)
    if not history:
        flash('Artwork not found', 'warning')
        return redirect(url_for('home'))
    if request.method == 'GET':
        latest = history[-1]
        return render_template('transfer.html', artwork=latest)
    # POST
    current_owner = request.form.get('current_owner')
    new_owner = request.form.get('new_owner')
    if not new_owner:
        flash('New owner name required', 'danger')
        return redirect(url_for('transfer', art_hash=art_hash))
    latest = history[-1]
    if not current_owner or current_owner.strip() != latest.get('owner'):
        flash('Current owner verification failed. Transfer aborted.', 'danger')
        return redirect(url_for('transfer', art_hash=art_hash))
    # build payload and verify signature (or sign with provided private key)
    # payload: artwork_hash|current_owner|new_owner
    payload = f"{art_hash}|{current_owner}|{new_owner}".encode()

    signature_b64 = request.form.get('signature')
    priv_text = request.form.get('private_key')
    signature = None

    if priv_text:
        # sign with provided private key (PEM)
        try:
            priv = serialization.load_pem_private_key(priv_text.encode(), password=None)
            sig = priv.sign(payload, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH), hashes.SHA256())
            signature = base64.b64encode(sig).decode()
        except Exception as e:
            flash('Invalid private key provided', 'danger')
            return redirect(url_for('transfer', art_hash=art_hash))
    elif signature_b64:
        signature = signature_b64.strip()
    else:
        flash('Signature or private key required to authorize transfer', 'danger')
        return redirect(url_for('transfer', art_hash=art_hash))

    # get registered public key from original registration block
    registration = history[0]
    owner_pub_pem = registration.get('owner_public_key')
    if not owner_pub_pem:
        flash('Owner public key not found; cannot verify signature', 'danger')
        return redirect(url_for('transfer', art_hash=art_hash))

    # verify signature
    try:
        pub = serialization.load_pem_public_key(owner_pub_pem.encode())
        pub.verify(base64.b64decode(signature), payload, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH), hashes.SHA256())
    except (InvalidSignature, ValueError, TypeError) as e:
        flash('Signature verification failed. Transfer aborted.', 'danger')
        return redirect(url_for('transfer', art_hash=art_hash))

    # verification succeeded; create transfer block including signature
    block = chain.transfer_ownership(art_hash, new_owner, signature=signature, owner_public_key=owner_pub_pem)
    flash('Ownership transferred — Certificate ID: %s' % art_hash[:12], 'success')
    return redirect(url_for('artwork', art_hash=art_hash))


@app.route('/explorer')
def explorer():
    blocks = chain.chain
    return render_template('explorer.html', blocks=blocks)


@app.route('/validate')
def validate():
    ok = chain.is_valid()
    if ok:
        flash('Blockchain integrity: OK', 'success')
    else:
        flash('Blockchain integrity: FAILED', 'danger')
    return redirect(url_for('explorer'))


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(debug=True, port=port)
