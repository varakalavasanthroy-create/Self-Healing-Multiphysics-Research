"""Telegram notification helper. Requires environment variables; never stores bot tokens."""
import os, urllib.parse, urllib.request, json

def send(text, chat_id=None):
    token=os.environ['SHC_TELEGRAM_BOT_TOKEN']
    chat_id=chat_id or os.environ['SHC_TELEGRAM_CHAT_ID']
    payload=urllib.parse.urlencode({'chat_id':chat_id,'text':text}).encode()
    req=urllib.request.Request(f'https://api.telegram.org/bot{token}/sendMessage',data=payload,method='POST')
    with urllib.request.urlopen(req,timeout=20) as response:
        result=json.load(response)
    if not result.get('ok'): raise RuntimeError('Telegram API rejected message')
    return {'ok':True,'message_id':result['result']['message_id']}

def get_me():
    token=os.environ['SHC_TELEGRAM_BOT_TOKEN']
    with urllib.request.urlopen(f'https://api.telegram.org/bot{token}/getMe',timeout=20) as response:
        result=json.load(response)
    if not result.get('ok'): raise RuntimeError('Telegram API rejected getMe')
    return {'ok':True,'bot_id':result['result']['id'],'username':result['result'].get('username')}
