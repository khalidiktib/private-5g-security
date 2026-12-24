"""Local educational model: signed challenge and hash-chained authorization log."""
import hashlib, json, secrets, time
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from cryptography.exceptions import InvalidSignature

class Registry:
    def __init__(self): self.blocks=[]
    def append(self, action, public_key):
        block={'index':len(self.blocks),'previous':self.blocks[-1]['hash'] if self.blocks else '0'*64,'action':action,'key':public_key.hex()}
        block['hash']=self.digest(block); self.blocks.append(block)
    @staticmethod
    def digest(block):
        return hashlib.sha256(json.dumps({k:v for k,v in block.items() if k!='hash'},sort_keys=True).encode()).hexdigest()
    def valid(self):
        prev='0'*64
        for i,b in enumerate(self.blocks):
            if b['index']!=i or b['previous']!=prev or b['hash']!=self.digest(b): return False
            prev=b['hash']
        return True
    def active(self, key):
        if not self.valid(): return False
        return next((b['action']=='grant' for b in reversed(self.blocks) if b['key']==key.hex()),False)

class Gateway:
    def __init__(self, registry, ttl=30): self.registry=registry; self.ttl=ttl; self.pending={}
    def challenge(self,key):
        now=time.monotonic(); self.pending={n:v for n,v in self.pending.items() if v[1]>now}
        nonce=secrets.token_bytes(32); self.pending[nonce]=(key,now+self.ttl); return nonce
    def verify(self,key,nonce,signature):
        entry=self.pending.pop(nonce,None)
        if entry is None or entry[0]!=key or time.monotonic()>=entry[1] or not self.registry.active(key): return False
        try: Ed25519PublicKey.from_public_bytes(key).verify(signature,b'private5g:telemetry:v1:'+nonce)
        except (InvalidSignature,ValueError): return False
        return True

def device():
    k=Ed25519PrivateKey.generate(); return k,k.public_key().public_bytes(Encoding.Raw,PublicFormat.Raw)
def sign(k,nonce): return k.sign(b'private5g:telemetry:v1:'+nonce)
