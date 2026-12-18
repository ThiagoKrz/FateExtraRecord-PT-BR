"""Adaptador experimental. Originais sempre abertos em modo de leitura."""
from pathlib import Path
from collections import Counter
import struct, re, json, argparse, hashlib

MAGIC=bytes.fromhex('0e147475674a03fc4a15909dc3377f1b')
def require(condition,msg):
    if not condition: raise ValueError(msg)
class Locres:
    def take(self,n):
        require(0<=n<=len(self.buf)-self.pos,'Truncado ou tamanho inválido')
        self.pos+=n
        return self.buf[self.pos-n:self.pos]
    def num(self): return int.from_bytes(self.take(4),'little',signed=True)
    def count(self):
        n=self.num()
        require(0<=n<=len(self.buf)//4,'Contagem inválida')
        return n
    def string(self):
        n=self.num()
        if n==0:return ''
        wide=n<0
        b=self.take(abs(n)*(2 if wide else 1))
        require(b.endswith(b'\0\0' if wide else b'\0'),'FString sem terminador')
        return b[:-2].decode('utf-16-le') if wide else b[:-1].decode('ascii')
    def __init__(self,buf):
        self.buf=buf
        self.sha=hashlib.sha256(buf).hexdigest()
        self.pos=0
        self.version=0
        self.values={}
        self.hashes={}
        self.slots={}
        self.raw=[]
        self.pool=[]
        if buf.startswith(MAGIC):
            self.pos=16
            self.version=self.take(1)[0]
            require(self.version in [1,2,3],'Versão não suportada')
        v=self.version
        if v:
            self.offset=struct.unpack('<q',self.take(8))[0]
            header=self.pos
            self.pos=self.offset
            require(header<=self.pos<len(buf),'Offset inválido')
            for _ in range(self.count()):
                start=self.pos
                self.pool.append(self.string())
                self.raw.append(buf[start:self.pos])
                if v>=2:self.num()
            require(self.pos==len(buf),'Dados após o dicionário')
            self.pos=header
        occurrences=Counter()
        entries=self.count() if v>=2 else None
        for _ in range(self.count()):
            if v>=2:self.take(4)
            ns=self.string()
            for _ in range(self.count()):
                if v>=2:self.take(4)
                pair=(ns,self.string())
                k=(*pair,occurrences[pair])
                occurrences[pair]+=1
                self.hashes[k]=self.take(4).hex()
                start=self.pos
                if v:
                    idx=self.num()
                    require(0<=idx<len(self.pool),'Índice inválido')
                    s=self.pool[idx]
                else:
                    idx=None
                    s=self.string()
                self.slots[k]=(start,self.pos,idx)
                self.values[k]=s
        require(self.pos==(self.offset if v else len(buf)),'Estrutura desconhecida')
        require(entries is None or entries==len(self.values),'Total incorreto')
