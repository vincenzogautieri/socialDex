import unittest
from copy import deepcopy
from API.proof import commitment,create_proof,verify_proof
from API.utils import verify_anchor,VerificationError,CHAIN_ID,NULL_ADDRESS,rpc_client

class ProofTests(unittest.TestCase):
    def setUp(self): self.p=create_proof('Title','Content è')
    def test_roundtrip(self): self.assertTrue(verify_proof('Title','Content è',self.p))
    def test_title_tampering(self): self.assertFalse(verify_proof('Other','Content è',self.p))
    def test_body_tampering(self): self.assertFalse(verify_proof('Title','Other',self.p))
    def test_nonce_tampering(self): self.assertFalse(verify_proof('Title','Content è',{**self.p,'nonce':'0'*64}))
    def test_version(self): self.assertFalse(verify_proof('Title','Content è',{**self.p,'version':'legacy'}))
    def test_randomized(self): self.assertNotEqual(self.p['digest'],create_proof('Title','Content è')['digest'])
    def test_ambiguous_boundaries(self): self.assertNotEqual(commitment('ab','c','0'*64),commitment('a','bc','0'*64))
    def test_invalid_proof(self):
        for p in (None,{}, {'version':self.p['version'],'digest':'x','nonce':None}): self.assertFalse(verify_proof('Title','Content è',p))
    def test_unicode_exact(self): self.assertNotEqual(commitment('é','x','0'*64),commitment('e\u0301','x','0'*64))
    def test_bad_nonce(self):
        with self.assertRaises(ValueError): commitment('a','b','bad')

class AnchorTests(unittest.TestCase):
    def setUp(self):
        self.digest='a'*64; self.tx='0x'+'b'*64; self.block='0x'+'c'*64
        self.data={'eth_chainId':hex(CHAIN_ID),'eth_getTransactionByHash':{'hash':self.tx,'to':NULL_ADDRESS,'value':'0x0','input':'0x'+self.digest,'blockHash':self.block,'blockNumber':'0x10'},'eth_getTransactionReceipt':{'transactionHash':self.tx,'to':NULL_ADDRESS,'status':'0x1','blockHash':self.block,'blockNumber':'0x10'}}
        self.canonical={'hash':self.block,'number':'0x10','timestamp':'0x1234','transactions':[self.tx]}; self.final={'number':'0x11'}
    def rpc(self,m,p): return deepcopy(self.final if p==['finalized',False] else self.canonical if m=='eth_getBlockByNumber' else self.data[m])
    def verify(self): return verify_anchor(self.digest,self.tx,self.rpc)
    def test_finalized(self): self.assertEqual(self.verify()['block_number'],16)
    def test_wrong_chain(self):
        self.data['eth_chainId']='0x1'
        with self.assertRaises(VerificationError): self.verify()
    def test_pending(self):
        self.data['eth_getTransactionReceipt']=None
        with self.assertRaises(VerificationError): self.verify()
    def test_reverted(self):
        self.data['eth_getTransactionReceipt']['status']='0x0'
        with self.assertRaises(VerificationError): self.verify()
    def test_wrong_digest(self):
        self.data['eth_getTransactionByHash']['input']='0x'+'d'*64
        with self.assertRaises(VerificationError): self.verify()
    def test_wrong_recipient(self):
        self.data['eth_getTransactionByHash']['to']='0x'+'1'*40
        with self.assertRaises(VerificationError): self.verify()
    def test_nonzero_value(self):
        self.data['eth_getTransactionByHash']['value']='0x1'
        with self.assertRaises(VerificationError): self.verify()
    def test_unfinalized(self):
        self.final['number']='0xf'
        with self.assertRaises(VerificationError): self.verify()
    def test_reorg(self):
        self.canonical['hash']='0x'+'e'*64
        with self.assertRaises(VerificationError): self.verify()
    def test_not_in_block(self):
        self.canonical['transactions']=[]
        with self.assertRaises(VerificationError): self.verify()
    def test_malformed(self):
        self.data['eth_getTransactionByHash']={'hash':self.tx}
        with self.assertRaises(VerificationError): self.verify()
    def test_wrong_tx_hash(self):
        self.data['eth_getTransactionReceipt']['transactionHash']='0x'+'e'*64
        with self.assertRaises(VerificationError): self.verify()
    def test_invalid_rpc_url(self):
        with self.assertRaises(VerificationError): rpc_client('http://localhost:8000')
