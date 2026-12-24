import unittest
from auth.model import Registry,Gateway,device,sign
class TestAuth(unittest.TestCase):
    def setUp(self):
        self.r=Registry(); self.g=Gateway(self.r); self.k,self.p=device(); self.r.append('grant',self.p)
    def attempt(self,k,p):
        n=self.g.challenge(p); return self.g.verify(p,n,sign(k,n))
    def test_valid(self): self.assertTrue(self.attempt(self.k,self.p))
    def test_unknown(self): self.assertFalse(self.attempt(*device()))
    def test_wrong_signature(self): self.assertFalse(self.attempt(device()[0],self.p))
    def test_replay(self):
        n=self.g.challenge(self.p); s=sign(self.k,n); self.assertTrue(self.g.verify(self.p,n,s)); self.assertFalse(self.g.verify(self.p,n,s))
    def test_revoked(self): self.r.append('revoke',self.p); self.assertFalse(self.attempt(self.k,self.p))
    def test_expired(self): self.g.ttl=0; self.assertFalse(self.attempt(self.k,self.p))
    def test_tampered(self): self.r.blocks[0]['action']='revoke'; self.assertFalse(self.r.valid()); self.assertFalse(self.attempt(self.k,self.p))
