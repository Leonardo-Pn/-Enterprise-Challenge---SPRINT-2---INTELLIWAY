# Limites de decisão

Valores provisórios de demonstração: `ALLOW < 0.25`, `REVIEW 0.25–0.74`, `BLOCK >= 0.75`. **Não são thresholds empiricamente aprovados.**

Procedimento recomendado: (1) treinar baselines, (2) gerar ROC no validation, (3) escolher ALLOW para reduzir falso positivos em texto benigno, (4) escolher BLOCK para atingir recall de ataque definido pelo grupo mantendo FPR hard-negative aceitável, (5) deixar zona REVIEW entre limites, (6) congelar thresholds e reportar teste apenas uma vez. Thresholds finais devem ser documentados com curvas e resultados observados.
