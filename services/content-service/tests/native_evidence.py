"""Durable private inventory for the Content fixture proofs, reserved before mutation."""
import json
import os
from pathlib import Path


class Evidence:
    def __init__(self,path,inventory=None):
        self.path=Path(path)
        fd=os.open(self.path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'w') as output:
            json.dump({'complete':False,'inventory':inventory or {}},output,indent=2)
            output.flush();os.fsync(output.fileno())
        journal=Path(str(self.path)+'.journal')
        self.fd=os.open(journal,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        # Persist file names as well as contents before any SQL/provider mutation.
        parent=os.open(self.path.parent,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(parent)
        finally:os.close(parent)
        self.record({'event':'proof_started','inventory':inventory or {}})

    def record(self,value):
        data=(json.dumps(value,sort_keys=True)+'\n').encode()
        with os.fdopen(os.dup(self.fd),'ab',buffering=0) as output:output.write(data);os.fsync(output.fileno())

    def finish(self,value):
        self.record({'event':'proof_completed'})
        # This descriptor is owned by this proof, never a caller's occupied output.
        with self.path.open('w') as output:
            json.dump({'complete':True,**value},output,indent=2);output.write('\n');output.flush();os.fsync(output.fileno())
        self.close()

    def close(self):
        if self.fd is not None:os.close(self.fd);self.fd=None
