"""Gmail SMTP notification helper. Uses an app password or OAuth-capable relay via env vars."""
import os, smtplib, ssl
from email.message import EmailMessage

def send(subject, body, recipient=None):
    sender=os.environ['SHC_GMAIL_USER']; password=os.environ['SHC_GMAIL_APP_PASSWORD']
    recipient=recipient or os.environ['SHC_GMAIL_RECIPIENT']
    message=EmailMessage(); message['From']=sender; message['To']=recipient; message['Subject']=subject; message.set_content(body)
    context=ssl.create_default_context()
    with smtplib.SMTP('smtp.gmail.com',587,timeout=20) as smtp:
        smtp.ehlo(); smtp.starttls(context=context); smtp.ehlo(); smtp.login(sender,password); smtp.send_message(message)
    return {'ok':True,'recipient':recipient}

def authenticate():
    sender=os.environ['SHC_GMAIL_USER']; password=os.environ['SHC_GMAIL_APP_PASSWORD']
    context=ssl.create_default_context()
    with smtplib.SMTP('smtp.gmail.com',587,timeout=20) as smtp:
        smtp.ehlo(); smtp.starttls(context=context); smtp.ehlo(); smtp.login(sender,password)
    return {'ok':True,'user':sender}
