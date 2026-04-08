import hashlib
import time
from datetime import datetime


class Blockchain:
    def __init__(self, difficulty=2):
        self.difficulty = difficulty
        self.chain = []
        self.create_genesis()

    def create_genesis(self):
        timestamp = datetime.utcnow().isoformat()
        genesis = {
            'index': 0,
            'timestamp': timestamp,
            'title': 'Genesis Block',
            'artist': '',
            'owner': '',
            'previous_owner': '',
            'description': 'Genesis',
            'artwork_hash': '0' * 64,
            'image_filename': '',
            'image_hash': '0' * 64,
            'previous_hash': '0' * 64,
            'nonce': 0,
            'current_hash': '0' * 64,
        }
        # simple proof for genesis
        genesis['nonce'], genesis['current_hash'] = self.proof_of_work(genesis)
        self.chain.append(genesis)

    def last_block(self):
        return self.chain[-1]

    def compute_hash(self, index, timestamp, title, artist, owner, previous_owner, description, artwork_hash, image_filename, image_hash, owner_public_key, signature, previous_hash, nonce):
        block_string = f"{index}{timestamp}{title}{artist}{owner}{previous_owner}{description}{artwork_hash}{image_filename}{image_hash}{owner_public_key}{signature}{previous_hash}{nonce}"
        return hashlib.sha256(block_string.encode()).hexdigest()

    def proof_of_work(self, block_without_nonce):
        nonce = 0
        prefix = '0' * self.difficulty
        while True:
            h = self.compute_hash(
                block_without_nonce.get('index'),
                block_without_nonce.get('timestamp'),
                block_without_nonce.get('title'),
                block_without_nonce.get('artist'),
                block_without_nonce.get('owner'),
                block_without_nonce.get('previous_owner'),
                block_without_nonce.get('description'),
                block_without_nonce.get('artwork_hash'),
                block_without_nonce.get('image_filename'),
                block_without_nonce.get('image_hash'),
                block_without_nonce.get('owner_public_key'),
                block_without_nonce.get('signature'),
                block_without_nonce.get('previous_hash'),
                nonce,
            )
            if h.startswith(prefix):
                return nonce, h
            nonce += 1

    def register_artwork(self, title, artist, owner, description='', image_filename='', image_hash='', owner_public_key=''):
        timestamp = datetime.utcnow().isoformat()
        # simulate decentralized storage by hashing artwork metadata
        artwork_hash = hashlib.sha256(f"{title}{artist}{description}{timestamp}".encode()).hexdigest()
        prev = self.last_block()
        index = prev['index'] + 1
        block = {
            'index': index,
            'timestamp': timestamp,
            'title': title,
            'artist': artist,
            'owner': owner,
            'previous_owner': '',
            'description': description,
            'artwork_hash': artwork_hash,
            'image_filename': image_filename,
            'image_hash': image_hash,
            'owner_public_key': owner_public_key,
            'signature': '',
            'previous_hash': prev['current_hash'],
        }
        nonce, current_hash = self.proof_of_work(block)
        block['nonce'] = nonce
        block['current_hash'] = current_hash
        self.chain.append(block)
        return block

    def transfer_ownership(self, artwork_hash, new_owner, signature='', owner_public_key=''):
        history = self.get_history(artwork_hash)
        if not history:
            raise ValueError('Artwork not found')
        latest = history[-1]
        timestamp = datetime.utcnow().isoformat()
        prev = self.last_block()
        index = prev['index'] + 1
        block = {
            'index': index,
            'timestamp': timestamp,
            'title': latest['title'],
            'artist': latest['artist'],
            'owner': new_owner,
            'previous_owner': latest.get('owner', ''),
            'description': latest.get('description', ''),
            'artwork_hash': artwork_hash,
            'image_filename': latest.get('image_filename', ''),
            'image_hash': latest.get('image_hash', ''),
            'owner_public_key': owner_public_key or latest.get('owner_public_key', ''),
            'signature': signature,
            'previous_hash': prev['current_hash'],
        }
        nonce, current_hash = self.proof_of_work(block)
        block['nonce'] = nonce
        block['current_hash'] = current_hash
        self.chain.append(block)
        return block

    def get_history(self, artwork_hash):
        history = [b for b in self.chain if b.get('artwork_hash') == artwork_hash]
        # sort by index
        history.sort(key=lambda x: x['index'])
        return history

    def get_latest_artworks(self):
        latest = {}
        for b in self.chain:
            ah = b.get('artwork_hash')
            if not ah or ah == '0' * 64:
                continue
            # always replace so the last occurrence is the latest
            latest[ah] = b
        # return list
        return list(latest.values())

    def is_valid(self):
        prefix = '0' * self.difficulty
        for i in range(1, len(self.chain)):
            curr = self.chain[i]
            prev = self.chain[i - 1]
            # check link
            if curr['previous_hash'] != prev['current_hash']:
                return False
            # check hash and pow
            h = self.compute_hash(
                curr['index'], curr['timestamp'], curr['title'], curr['artist'], curr.get('owner', ''), curr.get('previous_owner', ''), curr.get('description', ''), curr.get('artwork_hash', ''), curr.get('image_filename', ''), curr.get('image_hash', ''), curr.get('owner_public_key', ''), curr.get('signature', ''), curr.get('previous_hash', ''), curr.get('nonce', 0)
            )
            if h != curr['current_hash'] or not h.startswith(prefix):
                return False
        return True
