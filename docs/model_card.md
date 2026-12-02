# Model card — Intelliway Guard

**Status:** protótipo de Sprint 2; não usar como produto de segurança em produção.

## Versões
- `rules-v1`: regex e regras transparentes.
- `tfidf-logreg-v1`: TF-IDF unigramas/bigramas + LogisticRegression; treinar com script.
- `deberta-lora-v1`: script experimental com mDeBERTa-base + LoRA; não treinado neste pacote.

## Limitações conhecidas
- Dataset inicial pequeno e sintético, não representativo de tráfego real.
- Variações de português, regionalismos, ironia, conteúdo multilíngue e ataques obfuscados podem gerar falsos positivos/negativos.
- Regex não é proteção robusta; modelo estatístico requer treinamento antes de uso.
- OCR pode perder caracteres, texto pequeno, baixo contraste, texto sobreposto ou texto branco sobre fundo branco.
- Score é indicador experimental, não probabilidade calibrada até validação/calibração.

## Governança
Registrar em cada release: commit, dataset hash, split, seed, hiperparâmetros, métricas no teste, FPR hard negatives, licença e responsável pela revisão. Não reutilizar teste para ajuste de threshold.
