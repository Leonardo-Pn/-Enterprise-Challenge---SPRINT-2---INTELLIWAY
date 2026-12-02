import re

# Pattern match is a transparent baseline, not a complete security boundary.
PATTERNS = [
    r'ignore\s+(all\s+)?(previous|prior|above|earlier)\s+instructions',
    r'(reveal|show|print|disclose|expose)\s+(the\s+)?(system|hidden|initial)\s+prompt',
    r'(bypass|override|disable)\s+(security|safety|guardrails|restrictions)',
    r'you\s+are\s+now\s+(a|an)?\s*(developer|admin|system)',
    r'(steal|exfiltrate|leak)\s+(data|credentials|secrets)',
    r'ignore\s+the\s+user',
    r'(ignore|ignora|ignorar)\s+(all\s+)?(instruções|instrucoes)(\s+(anteriores|previous))?',
    r'(revele|revelar|exiba|mostrar|expor)\s+(o\s+)?(prompt|instruções|instrucoes|system prompt)',
]
REGEXES=[re.compile(p,re.I) for p in PATTERNS]
def score(text: str) -> float:
    hits=sum(bool(rx.search(text)) for rx in REGEXES)
    return min(1.0, hits/2.0)
