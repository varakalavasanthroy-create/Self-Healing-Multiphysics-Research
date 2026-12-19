import json, os
from pathlib import Path
from integrations.telegram_notify import get_me
try:
    result=get_me()
    report={'status':'WORKING','scope':'Telegram getMe authentication test only; no message sent','bot':result}
except Exception as exc:
    report={'status':'BLOCKED','error_type':type(exc).__name__,'message':str(exc)[:300]}
Path(__file__).resolve().parents[1].joinpath('reports/telegram-test.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
