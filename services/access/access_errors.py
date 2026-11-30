"""Shared Access failures and monotonic execution deadlines."""
import time

class AccessFailure(Exception):
    def __init__(self,status,error_id):self.status=status;self.error_id=error_id

def remaining(deadline):
    value=deadline-time.monotonic()
    if value<=0:raise AccessFailure(503,'authorization_unavailable')
    return value

