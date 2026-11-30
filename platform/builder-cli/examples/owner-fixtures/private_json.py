"""Opt-in build/test fixture custody; no endpoints, credentials or owner policy defaults."""
import json,os,stat
from pathlib import Path
class FixtureError(ValueError):
    def __init__(self):super().__init__('private_fixture_invalid')
def pairs(items):
    result={}
    for key,value in items:
        if key in result:raise ValueError()
        result[key]=value
    return result

def read_private_json(path,limit=16*1024*1024):
    try:
        if type(limit) is not int or not 0<limit<=16*1024*1024:raise ValueError()
        path=Path(path);fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
        with os.fdopen(fd,'rb') as source:
            before=os.fstat(source.fileno())
            if not stat.S_ISREG(before.st_mode) or stat.S_IMODE(before.st_mode)!=0o600 or before.st_uid!=os.getuid() or before.st_nlink!=1:raise ValueError()
            raw=source.read(limit+1);after=os.stat(path,follow_symlinks=False)
            if len(raw)>limit or (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)!=(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns):raise ValueError()
        value=json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError()))
        pending=[(value,0)];nodes=0
        while pending:
            item,depth=pending.pop();nodes+=1
            if depth>64 or nodes>100000:raise ValueError()
            if type(item) is dict:pending.extend((v,depth+1) for v in item.values())
            elif type(item) is list:pending.extend((v,depth+1) for v in item)
        return value
    except Exception:raise FixtureError() from None

def write_new_private_json(path,value):
    """Exclusive publication; never overwrites retained fixtures/failed evidence."""
    try:
        raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
        path=Path(path);fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'wb') as output:output.write(raw);output.flush();os.fsync(output.fileno())
    except Exception:raise FixtureError() from None
