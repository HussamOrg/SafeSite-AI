"""Fetch an explicitly approved checkpoint into the cloud volume; never bake it into Git."""
import hashlib
import os
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

EXPECTED='d3856ef9f52672036d848899d7591aa532f3019bc992346c3a8b38c9147f97a8'
SIZE=5507546

def valid(path):
    return path.is_file() and path.stat().st_size==SIZE and hashlib.sha256(path.read_bytes()).hexdigest()==EXPECTED

def prepare_model(storage):
    if os.environ.get('SAFESITE_MODEL_HOSTING_APPROVED')!='yes':raise RuntimeError('Model hosting approval is required.')
    folder=Path(storage)/'models';folder.mkdir(exist_ok=True);target=folder/'safesite_v1.pt'
    if valid(target):return target
    if target.exists():raise RuntimeError('Stored model integrity check failed; refusing replacement.')
    url=os.environ.get('SAFESITE_MODEL_URL','');parsed=urlsplit(url)
    if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password:
        raise RuntimeError('Provision the approved model on the volume or set its approved HTTPS download URL.')
    class HTTPSOnly(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            if urlsplit(newurl).scheme!='https':raise ValueError('HTTPS required')
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    partial=folder/'safesite_v1.download'
    try:
        with urllib.request.build_opener(HTTPSOnly).open(url,timeout=60) as response,partial.open('wb') as output:
            total=0
            while block:=response.read(65536):
                total+=len(block)
                if total>SIZE:raise ValueError('Size mismatch')
                output.write(block)
        if not valid(partial):raise ValueError('Integrity mismatch')
        partial.replace(target)
        return target
    except Exception:
        partial.unlink(missing_ok=True)
        # Never include signed URLs, response text or request headers in logs.
        raise RuntimeError('Approved model download failed integrity or connectivity checks.') from None
