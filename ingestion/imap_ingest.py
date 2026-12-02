"""IMAP mailbox ingest demo. Configure env vars; fetched mail is untrusted input."""
import os, imaplib, email, requests
API=os.getenv('API_URL','http://localhost:8000/v1/analyze')
def ingest():
 mail=imaplib.IMAP4_SSL(os.environ['IMAP_HOST']); mail.login(os.environ['IMAP_USER'],os.environ['IMAP_PASSWORD']); mail.select('INBOX')
 _, ids=mail.search(None,'UNSEEN')
 for mid in ids[0].split():
  _,data=mail.fetch(mid,'(RFC822)'); msg=email.message_from_bytes(data[0][1]); body=''
  for part in msg.walk():
   if part.get_content_type()=='text/plain':
    try: body+=part.get_payload(decode=True).decode(part.get_content_charset() or 'utf-8','replace')
    except Exception: pass
  payload={'text':f"Subject: {msg.get('Subject','')}\nFrom: {msg.get('From','')}\n\n{body}",'source_type':'EMAIL','language':'pt-BR','metadata':{'ingestion':'imap-demo'}}
  response=requests.post(API,json=payload,timeout=10); print(mid.decode(),response.status_code,response.json())
 mail.logout()
if __name__=='__main__': ingest()
