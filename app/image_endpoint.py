# Integrate router in main.py with: app.include_router(image_router)
from fastapi import APIRouter, UploadFile, File, HTTPException
from ocr.pipeline import extract_text
from PIL import UnidentifiedImageError
import pytesseract
from app.detector import analyze
from app.events import record
import uuid,time,logging
import os
router=APIRouter()
MAX_CHARS=int(os.getenv('MAX_TEXT_CHARS','12000'))
ALLOW=float(os.getenv('ALLOW_THRESHOLD','0.25'))
BLOCK=float(os.getenv('BLOCK_THRESHOLD','0.75'))
@router.post('/v1/analyze-image')
async def analyze_image(file: UploadFile=File(...)):
 if not file.content_type or not file.content_type.startswith('image/'): raise HTTPException(415,detail={'error':'invalid_image','message':'Envie arquivo de imagem.'})
 raw=await file.read(5_000_001)
 if len(raw)>5_000_000: raise HTTPException(413,detail={'error':'image_too_large','message':'Imagem excede 5 MB.'})
 import tempfile,os
 suffix=os.path.splitext(file.filename or '.png')[1] or '.png'
 try:
  with tempfile.NamedTemporaryFile(suffix=suffix) as tmp:
   tmp.write(raw);tmp.flush();text=extract_text(tmp.name)
 except pytesseract.TesseractNotFoundError:
  raise HTTPException(503,detail={'error':'ocr_unavailable','message':'O servico de OCR nao esta disponivel.'})
 except (UnidentifiedImageError, OSError):
  raise HTTPException(415,detail={'error':'invalid_image','message':'O arquivo enviado nao e uma imagem valida.'})
 except Exception:
  logging.exception('image OCR failure')
  raise HTTPException(500,detail={'error':'analysis_failed','message':'Nao foi possivel analisar a imagem.'})
 if not text.strip(): raise HTTPException(422,detail={'error':'ocr_empty','message':'Não foi possível extrair texto da imagem.'})
 if len(text)>MAX_CHARS: raise HTTPException(413,detail={'error':'text_too_large','message':f'OCR text exceeds the {MAX_CHARS} character limit.'})
 start=time.perf_counter();risk,version=analyze(text); decision='ALLOW' if risk<ALLOW else ('BLOCK' if risk>=BLOCK else 'REVIEW');trace=str(uuid.uuid4());latency=(time.perf_counter()-start)*1000
 try: record(trace,'IMAGE_TEXT',decision,risk,version,latency)
 except Exception: logging.exception('event persistence failure')
 return {'decision':decision,'risk_score':round(risk,4),'trace_id':trace,'source_type':'IMAGE_TEXT','model_version':version}
