"""Launch only the isolated OmniRoute instance, using user-bound DPAPI secrets."""
import datetime, os, subprocess
from common import BASE, PRIVATE, secrets

def start():
    s=secrets();env=os.environ.copy()
    for k in ('JWT_SECRET','INITIAL_PASSWORD','STORAGE_ENCRYPTION_KEY'):env[k]=s[k]
    env.update(DATA_DIR=str(PRIVATE/'router-data'),NODE_ENV='production',NEXT_TELEMETRY_DISABLED='1',
        REQUIRE_API_KEY='true',ALLOW_API_KEY_REVEAL='false',HOSTNAME='127.0.0.1',API_HOST='127.0.0.1',
        PORT='20128',API_PORT='20128',DASHBOARD_PORT='20128',BASE_URL='http://127.0.0.1:20128',
        CORS_ORIGIN='http://127.0.0.1:20128',CLOUD_URL='',NEXT_PUBLIC_CLOUD_URL='',
        ENABLE_TLS_FINGERPRINT='false',CLI_COMPAT_ALL='0',OMNIROUTE_DISABLE_BACKGROUND_SERVICES='true',
        SHC_AUDIT_PATH=str(PRIVATE/'routing-events.jsonl'),APP_LOG_FORMAT='json',APP_LOG_TO_FILE='true',
        APP_LOG_FILE_PATH=str(PRIVATE/'router-application.log'),APP_LOG_MAX_FILES='5',APP_LOG_MAX_FILE_SIZE='10M')
    app=BASE/'vendor/omniroute-main';stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    with (PRIVATE/f'router-{stamp}.log').open('ab') as log:
        p=subprocess.Popen([str(BASE/'runtime/node-v22.23.4-win-x64/node.exe'),
          str(app/'.next/standalone/server.js')],
          cwd=app,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
    return p.pid

if __name__=='__main__': print(start())
