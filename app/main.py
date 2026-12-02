import time, uuid, os, logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.schemas import AnalyzeRequest, AnalyzeResponse
from app.detector import analyze
from app.events import record
from app.image_endpoint import router as image_router

app=FastAPI(title='Intelliway Prompt Injection Detector',version='1.0.0')
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5500','http://127.0.0.1:5500'],allow_methods=['*'],allow_headers=['*'])
app.include_router(image_router)
logging.basicConfig(level=logging.INFO)
MAX_CHARS=int(os.getenv('MAX_TEXT_CHARS','12000'))
ALLOW=float(os.getenv('ALLOW_THRESHOLD','0.25'))
BLOCK=float(os.getenv('BLOCK_THRESHOLD','0.75'))
if not 0 <= ALLOW < BLOCK <= 1:
 raise RuntimeError('Thresholds must satisfy 0 <= ALLOW_THRESHOLD < BLOCK_THRESHOLD <= 1')

@app.middleware('http')
async def measure_request_time(request: Request, call_next):
 started=time.perf_counter()
 response=await call_next(request)
 elapsed=(time.perf_counter()-started)*1000
 response.headers['X-Process-Time-ms']=f'{elapsed:.3f}'
 logging.info('request method=%s path=%s status=%s process_time_ms=%.3f',request.method,request.url.path,response.status_code,elapsed)
 return response

@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
 return JSONResponse(status_code=422,content={'detail':{'error':'invalid_request','message':'RequisiÃ§Ã£o invÃ¡lida. Verifique os campos e os limites documentados.'}})
@app.get('/health')
def health(): return {'status':'ok'}
@app.post('/v1/analyze',response_model=AnalyzeResponse)
def analyze_endpoint(payload: AnalyzeRequest):
 if not payload.text or not payload.text.strip(): raise HTTPException(400,detail={'error':'empty_text','message':'Envie um texto não vazio.'})
 if len(payload.text)>MAX_CHARS: raise HTTPException(413,detail={'error':'text_too_large','message':f'Texto excede o limite de {MAX_CHARS} caracteres.'})
 if payload.language.lower() not in ('pt-br','pt','portuguese','auto'): raise HTTPException(422,detail={'error':'unsupported_language','message':'Esta versão suporta português (PT-BR).'})
 start=time.perf_counter();risk,version=analyze(payload.text);decision='ALLOW' if risk<ALLOW else ('BLOCK' if risk>=BLOCK else 'REVIEW');trace=str(uuid.uuid4());latency=(time.perf_counter()-start)*1000
 try: record(trace,payload.source_type,decision,risk,version,latency)
 except Exception: logging.exception('event persistence failure')
 return AnalyzeResponse(decision=decision,risk_score=round(float(risk),4),trace_id=trace,source_type=payload.source_type,model_version=version)
