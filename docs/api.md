# API v1

Implementacao atual: a resposta de imagem nao devolve o texto OCR e o conteudo nao e persistido. `X-Process-Time-ms` mede o processamento HTTP; latencia no SQLite e apenas do detector. Nenhuma amostra de latencia foi coletada aqui.
Errata: a descricao subsequente de `extracted_text` esta obsoleta; a resposta efetiva nao contem esse campo.
Falha do executavel Tesseract retorna 503 `ocr_unavailable`; falha interna de OCR retorna 500 com mensagem generica. Imagem acima de 5 MB retorna 413 antes de carregar o arquivo completo em memoria.
- `GET /health`: health check.
- `POST /v1/analyze`: JSON `{ "text": "...", "source_type": "TEXT", "language": "pt-BR", "metadata": {} }`.
- `POST /v1/analyze-image`: upload multipart `file` (imagem até 5 MB), OCR, análise; resposta inclui `extracted_text` para demonstração. Não expor texto OCR em produção sem política de privacidade.

Erros: 400 texto vazio; 413 texto/imagem acima do limite; 415 arquivo não imagem; 422 idioma não suportado ou OCR vazio; 500 erro inesperado. O framework pode devolver erros de validação 422. `trace_id` é UUID. Eventos SQLite persistem timestamp, source, decisão, score, versão e latência; conteúdo original não é armazenado.

Limite texto: 12.000 caracteres. Score é heurístico/modelo experimental. API não chama LLM.
