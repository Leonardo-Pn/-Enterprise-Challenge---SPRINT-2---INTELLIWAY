import sqlite3, os
DB=os.getenv('DATABASE_PATH','events.sqlite3')
def record(trace_id, source_type, decision, score, model_version, latency_ms):
    with sqlite3.connect(DB) as con:
        con.execute("CREATE TABLE IF NOT EXISTS analysis_events(trace_id TEXT PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP, source_type TEXT, decision TEXT, risk_score REAL, model_version TEXT, latency_ms REAL)")
        con.execute("INSERT INTO analysis_events(trace_id,source_type,decision,risk_score,model_version,latency_ms) VALUES(?,?,?,?,?,?)",(trace_id,source_type,decision,score,model_version,latency_ms))
        con.commit()
