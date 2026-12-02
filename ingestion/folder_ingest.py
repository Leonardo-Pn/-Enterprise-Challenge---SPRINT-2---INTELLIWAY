"""Read .txt files from a simulated shared folder and call local API."""
import argparse,requests
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--folder',default='ingestion/samples');p.add_argument('--api',default='http://localhost:8000/v1/analyze');a=p.parse_args()
 from pathlib import Path
 for f in Path(a.folder).glob('*.txt'):
  payload={'text':f.read_text(encoding='utf-8'),'source_type':'DOCUMENT','language':'pt-BR','metadata':{'filename':f.name}}
  r=requests.post(a.api,json=payload,timeout=10); print(f.name,r.status_code,r.json())
