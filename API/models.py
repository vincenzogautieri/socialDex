from django.conf import settings
from django.db import models
from .proof import VERSION, create_proof, verify_proof

class Post(models.Model):
    title = models.CharField(max_length=200)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    datetime = models.DateTimeField(auto_now_add=True)
    content = models.TextField()
    hash = models.CharField(max_length=64, default=None, null=True)
    tx_id = models.CharField(max_length=66, default=None, null=True)
    proof_version = models.CharField(max_length=32, blank=True, default='')
    nonce = models.CharField(max_length=64, blank=True, default='')
    anchor = models.JSONField(default=dict, blank=True)

    def seal(self):
        proof = create_proof(self.title, self.content)
        self.proof_version, self.nonce, self.hash = proof['version'], proof['nonce'], proof['digest']

    def proof(self):
        return {'version':self.proof_version,'nonce':self.nonce,'digest':self.hash}

    @property
    def integrity_ok(self):
        return verify_proof(self.title,self.content,self.proof())

    @property
    def status(self):
        if self.proof_version != VERSION: return 'Legacy / unverified'
        if not self.integrity_ok: return 'Integrity mismatch'
        if self.anchor and self.anchor.get('tx_id') == self.tx_id and self.anchor.get('digest') == self.hash:
            return 'Sepolia verified (cached)'
        return 'Local proof only'

    def __str__(self): return self.title
