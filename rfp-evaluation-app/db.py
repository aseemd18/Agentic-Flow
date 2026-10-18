from __future__ import annotations
import json, sqlite3
from pathlib import Path
import os
ROOT = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv('RFP_DB_PATH', ROOT / 'data' / 'rfp_eval.db'))
DEFAULT_CRITERIA = [(1,'Technical Capability','Architecture, integrations, scalability, and technical fit.',30.0,10,1),(2,'Implementation Plan','Timeline, milestones, staffing, and risk plan.',20.0,10,1),(3,'Commercial Value','Pricing clarity, total cost, and assumptions.',20.0,10,1),(4,'Security & Compliance','Controls, certifications, privacy, and auditability.',20.0,10,1),(5,'Support & Experience','Support model, similar projects, and references.',10.0,10,1)]
def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True); c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
def init_db():
    with connect() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS evaluation_criteria(criterion_id INTEGER PRIMARY KEY,name TEXT NOT NULL,description TEXT NOT NULL,weight REAL NOT NULL CHECK(weight>=0),max_score REAL NOT NULL CHECK(max_score>0),is_active INTEGER NOT NULL DEFAULT 1 CHECK(is_active IN(0,1))); CREATE TABLE IF NOT EXISTS rfp_runs(rfp_run_id TEXT PRIMARY KEY,created_at TEXT NOT NULL,status TEXT NOT NULL,criteria_json TEXT NOT NULL,warnings_json TEXT NOT NULL DEFAULT '[]'); CREATE TABLE IF NOT EXISTS supplier_results(result_id INTEGER PRIMARY KEY AUTOINCREMENT,rfp_run_id TEXT NOT NULL,supplier_name TEXT NOT NULL,submission_date TEXT NOT NULL,experience_rating REAL NOT NULL,absolute_score REAL NOT NULL,ppi REAL NOT NULL,final_rank INTEGER NOT NULL,result_json TEXT NOT NULL,FOREIGN KEY(rfp_run_id) REFERENCES rfp_runs(rfp_run_id)); CREATE INDEX IF NOT EXISTS idx_results_run ON supplier_results(rfp_run_id);''')
        if c.execute('SELECT COUNT(*) FROM evaluation_criteria').fetchone()[0]==0: c.executemany('INSERT INTO evaluation_criteria VALUES(?,?,?,?,?,?)',DEFAULT_CRITERIA)
def get_criteria(active_only=True):
    with connect() as c: return [dict(r) for r in c.execute('SELECT * FROM evaluation_criteria'+(' WHERE is_active=1' if active_only else '')+' ORDER BY criterion_id').fetchall()]
def save_criteria(rows):
    if not any(r['is_active'] for r in rows) or abs(sum(float(r['weight']) for r in rows if r['is_active'])-100)>0.01: raise ValueError('Active criterion weights must total 100%.')
    with connect() as c: c.executemany('UPDATE evaluation_criteria SET weight=?,is_active=? WHERE criterion_id=?',[(float(r['weight']),int(bool(r['is_active'])),int(r['criterion_id'])) for r in rows])
def persist_run(run_id,created_at,criteria,results,warnings):
    with connect() as c:
        c.execute('INSERT INTO rfp_runs VALUES(?,?,?,?,?)',(run_id,created_at,'completed',json.dumps(criteria),json.dumps(warnings)))
        c.executemany('INSERT INTO supplier_results(rfp_run_id,supplier_name,submission_date,experience_rating,absolute_score,ppi,final_rank,result_json) VALUES(?,?,?,?,?,?,?,?)',[(run_id,r['supplier_name'],r['submission_date'],r['experience_rating'],r['absolute_score'],r['ppi'],r['final_rank'],json.dumps(r,ensure_ascii=False)) for r in results])
