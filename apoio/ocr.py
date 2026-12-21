"""Leitura local, sem guardar imagens nem transcrições."""
import atexit
import base64
import os
from pathlib import Path
import struct
import subprocess
import threading

_lock = threading.Lock()
_proc = None


def fechar():
    global _proc
    with _lock:
        if _proc:
            _proc.stdin.close()
            try:
                _proc.wait(timeout=1)
            except subprocess.TimeoutExpired:
                _proc.kill()
                _proc.wait()
            _proc.stdout.close()
            _proc = None


atexit.register(fechar)


def reconhecer(buf, idioma):
    global _proc
    if (idioma not in ('pt','ja') or not buf.startswith(b'\x89PNG\r\n\x1a\n')
            or len(buf)<24 or not all(1<=n<=2400 for n in struct.unpack('>II',buf[16:24]))):
        raise ValueError('Recorte inválido.')
    if os.name!='nt':
        raise ValueError('O leitor precisa do OCR do Windows.')
    with _lock:
        if _proc is None or _proc.poll() is not None:
            shell=Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
            _proc=subprocess.Popen([shell,'-NoProfile','-NonInteractive','-File',Path(__file__).with_name('leitor.ps1')],
                stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW)
        limite=threading.Timer(12,_proc.kill)
        limite.start()
        try:
            _proc.stdin.write(idioma.encode()+b' '+base64.b64encode(buf)+b'\n')
            _proc.stdin.flush()
            linha=_proc.stdout.readline()
        finally:
            limite.cancel()
        if not linha.startswith(b'OK:'):
            raise ValueError('Não foi possível ler. Confira o idioma de OCR do Windows e a execução do leitor local.')
        return base64.b64decode(linha[3:]).decode('utf8')[:6000]
