"""Read-only Sepolia verification via explicitly configured trusted RPC."""
import json
import re
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
from .proof import valid_hex

CHAIN_ID = 11155111
NULL_ADDRESS = '0x' + '0'*40
class VerificationError(ValueError):
    pass

def rpc_client(url):
    parsed = urlsplit(url)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password:
        raise VerificationError('Configure a trusted HTTPS Sepolia RPC endpoint.')
    def call(method, params):
        data = json.dumps({'jsonrpc':'2.0','id':1,'method':method,'params':params}).encode()
        try:
            with urlopen(Request(url, data=data, headers={'Content-Type':'application/json'}), timeout=10) as response:
                raw = response.read(2_000_001)
            if len(raw) > 2_000_000:
                raise ValueError('Response too large')
            obj = json.loads(raw)
            if obj.get('id') != 1 or obj.get('jsonrpc') != '2.0' or 'error' in obj:
                raise ValueError('RPC error')
            return obj['result']
        except Exception:
            raise VerificationError('RPC unavailable or invalid response; no proof accepted.') from None
    return call

def verify_anchor(digest, tx_id, rpc):
    """Require exact 32-byte input, successful zero-value transaction, finalized canonical block."""
    if not valid_hex(digest, 64) or not isinstance(tx_id,str) or not re.fullmatch(r'0x[0-9a-fA-F]{64}', tx_id):
        raise VerificationError('Invalid digest or transaction ID.')
    tx_id = tx_id.lower()
    try:
        if int(rpc('eth_chainId', []),16) != CHAIN_ID:
            raise VerificationError('Wrong network; only Sepolia is accepted.')
        tx = rpc('eth_getTransactionByHash',[tx_id]); receipt = rpc('eth_getTransactionReceipt',[tx_id])
        if not tx or not receipt:
            raise VerificationError('Transaction missing or pending.')
        if (tx['hash'].lower()!=tx_id or receipt['transactionHash'].lower()!=tx_id
            or int(receipt['status'],16)!=1 or tx['to'].lower()!=NULL_ADDRESS
            or receipt['to'].lower()!=NULL_ADDRESS or int(tx['value'],16)!=0
            or tx['input'].lower()!='0x'+digest or tx['blockHash']!=receipt['blockHash']
            or int(tx['blockNumber'],16)!=int(receipt['blockNumber'],16)):
            raise VerificationError('Transaction does not match the proof protocol.')
        block = rpc('eth_getBlockByNumber',[receipt['blockNumber'],False]); finalized = rpc('eth_getBlockByNumber',['finalized',False])
        if (not block or not finalized or block['hash']!=receipt['blockHash']
            or int(block['number'],16)!=int(receipt['blockNumber'],16)
            or int(finalized['number'],16)<int(block['number'],16)
            or tx_id not in [h.lower() for h in block['transactions']]):
            raise VerificationError('Transaction is not in a finalized canonical block.')
        timestamp=int(block['timestamp'],16)
        if timestamp <= 0: raise ValueError('timestamp')
        return {'chain_id':CHAIN_ID,'tx_id':tx_id,'block_number':int(block['number'],16),'block_hash':block['hash'],'timestamp_unix':timestamp}
    except VerificationError: raise
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
        raise VerificationError('Malformed RPC evidence.') from None
