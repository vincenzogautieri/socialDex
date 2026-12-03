"""Versioned content commitment. No network, secrets or Django required."""
import hashlib
import hmac
import json
import re
import secrets

VERSION = 'socialdex-content-v2'

def valid_hex(value, length):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-f]{%d}' % length, value) is not None

def commitment(title, content, nonce):
    if not isinstance(title, str) or not isinstance(content, str) or not valid_hex(nonce, 64):
        raise ValueError('Invalid proof input')
    payload = json.dumps([VERSION, title, content, nonce], ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    return hashlib.sha256(payload).hexdigest()

def create_proof(title, content):
    nonce = secrets.token_hex(32)
    return {'version': VERSION, 'nonce': nonce, 'digest': commitment(title, content, nonce)}

def verify_proof(title, content, proof):
    try:
        return (proof['version'] == VERSION and valid_hex(proof['digest'], 64)
                and hmac.compare_digest(commitment(title, content, proof['nonce']), proof['digest']))
    except (TypeError, KeyError, ValueError):
        return False
