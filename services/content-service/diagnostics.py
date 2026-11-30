"""Selected Content operational observations, separate from business audit.

Only fixed categories and UUID references enter this logger. No exception object or
request/provider data is accepted. Its own handler remains active when Uvicorn's
third-party loggers are restricted to critical errors.
"""
import json
import logging
import math
from uuid import UUID

LOGGER=logging.getLogger('agriplatform.content')
LOGGER.setLevel(logging.INFO)
LOGGER.propagate=False
if not LOGGER.handlers:
    handler=logging.StreamHandler()
    handler.setFormatter(logging.Formatter('%(message)s'))
    LOGGER.addHandler(handler)

ACTIONS={'provider_construction','provider_preflight','transfer','teardown','audit'}
CATEGORIES={'none','provider_unavailable','incomplete','cancelled','audit_unavailable'}
OUTCOMES={'started','completed','failed','cancelled'}

def emit(action,category,outcome,operation_id,*,content_id=None,duration_ms=0):
    if action not in ACTIONS or category not in CATEGORIES or outcome not in OUTCOMES:
        raise ValueError('content_diagnostic_category_invalid')
    record={'service':'content','action':action,'error_category':category,'outcome':outcome,
            'operation_id':str(UUID(str(operation_id))),'duration_ms':round(max(0,float(duration_ms)),3)}
    if not math.isfinite(record['duration_ms']):record['duration_ms']=0
    if content_id is not None:
        try:record['content_id']=str(UUID(str(content_id)))
        except ValueError:pass
    LOGGER.info(json.dumps(record,sort_keys=True,separators=(',',':')))
