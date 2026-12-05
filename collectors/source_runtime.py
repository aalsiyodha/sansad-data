"""Private replay ledger, audited source controls and bounded transport (stdlib only)."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import time
from urllib.parse import urlsplit, parse_qsl
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[1]
def now():return datetime.now(timezone.utc).isoformat()
def digest(raw):return hashlib.sha256(raw).hexdigest()
def canonical(obj):return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":"))
def source_config():
    from collectors.source_policy import validate
    return validate(json.loads((ROOT/"config/source-manifests.json").read_text()))
def git_controls():
    data=json.loads((ROOT/"config/source-controls.json").read_text())
    if data.get("schema_version")!=1 or not isinstance(data.get("sources"),dict):raise ValueError("invalid source controls")
    for source,r in data["sources"].items():
        if source not in source_config() or r.get("status") not in ("paused","quarantined") or not all(r.get(k) for k in ("actor","reason","recorded_on")):raise ValueError("invalid Git control")
    return data["sources"]
def private_path(path):
    p=Path(path).expanduser().resolve()
    if p==ROOT or p.is_relative_to(ROOT) or ROOT.is_relative_to(p):raise ValueError("store/output must be outside checkout")
    return p
def check_url(url,m):
    u=urlsplit(url)
    if u.scheme!="https" or u.username or u.password or u.port not in (None,443) or u.hostname not in m["runtime"]["allowed_hosts"]:raise ValueError("unapproved origin")
    if any(re.fullmatch(r"api[_-]?key|token|password|secret|authorization",k,re.I) for k,v in parse_qsl(u.query)):raise ValueError("secret-bearing URL")
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise ValueError("redirect requires source review")
def fetch_bytes(url,rules):
    req=Request(url,headers={"User-Agent":"SansadData/1.0 (github.com/aalsiyodha/sansad-data; public data research)","Accept":"application/json, text/html, application/sparql-results+json"})
    with build_opener(NoRedirect()).open(req,timeout=rules["timeout_seconds"]) as res:
        return res.read(rules["max_response_bytes"]+1)

class Store:
    def __init__(self,path=None):
        root=private_path(path or os.environ.get("SANSAD_SOURCE_STORE") or Path.home()/".local/share/sansad-data/source-store")
        root.mkdir(mode=0o700,parents=True,exist_ok=True)
        if os.name=="posix" and root.stat().st_mode & 0o077:raise ValueError("private directory requires mode 0700")
        self.db=sqlite3.connect(root/"sources.sqlite3",timeout=120)
        if os.name=="posix":os.chmod(root/"sources.sqlite3",0o600)
        self.db.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE IF NOT EXISTS blob(hash TEXT PRIMARY KEY,body BLOB NOT NULL);
        CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY,source TEXT NOT NULL,scope TEXT NOT NULL,params TEXT NOT NULL,manifest_hash TEXT NOT NULL,started TEXT NOT NULL,finished TEXT,status TEXT NOT NULL,rows INTEGER,error TEXT,output_hash TEXT);
        CREATE TABLE IF NOT EXISTS pages(run TEXT NOT NULL REFERENCES runs(id),seq INTEGER NOT NULL,url TEXT NOT NULL,stamp TEXT NOT NULL,hash TEXT NOT NULL REFERENCES blob(hash),PRIMARY KEY(run,seq));
        CREATE TABLE IF NOT EXISTS state(source TEXT PRIMARY KEY,status TEXT NOT NULL,failures INTEGER NOT NULL,reason TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,source TEXT NOT NULL,stamp TEXT NOT NULL,actor TEXT NOT NULL,action TEXT NOT NULL,reason TEXT NOT NULL);
        """)
    def close(self):self.db.close()
    def state(self,source):
        return self.db.execute("SELECT status,failures,reason FROM state WHERE source=?",(source,)).fetchone() or ("active",0,"")
    def blocked(self,source):return source in git_controls() or self.state(source)[0]!="active"
    def change(self,source,action,actor,reason):
        if source not in source_config() or action not in ("pause","quarantine","resume") or not actor.strip() or not reason.strip():raise ValueError("source, actor and reason required")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            self.db.execute("INSERT OR REPLACE INTO state VALUES(?,?,?,?)",(source,{"pause":"paused","quarantine":"quarantined","resume":"active"}[action],0,reason))
            self.db.execute("INSERT INTO audit(source,stamp,actor,action,reason) VALUES(?,?,?,?,?)",(source,now(),actor,action,reason))
    def start(self,source,scope,params,runner,fetcher=None):
        m=source_config()[source];rules=m["runtime"];run=uuid4().hex
        self.db.execute("BEGIN IMMEDIATE")
        try:
            if self.blocked(source) or not rules["enabled"]:raise RuntimeError("source paused, disabled or quarantined")
            self.db.execute("INSERT INTO runs(id,source,scope,params,manifest_hash,started,status) VALUES(?,?,?,?,?,?,?)",(run,source,scope,canonical(params),digest(canonical(m).encode()),now(),"running"))
            seq=0;previous=0.0
            def transport(url):
                nonlocal seq,previous
                check_url(url,m)
                if seq>=rules["max_requests_per_run"]:raise ValueError("request cap")
                for retry in range(rules["retry_limit"]+1):
                    delay=60/rules["requests_per_minute"]-(time.monotonic()-previous)
                    if delay>0 and fetcher is None:time.sleep(delay)
                    previous=time.monotonic()
                    try:raw=(fetcher or fetch_bytes)(url,rules);break
                    except HTTPError as e:
                        if e.code not in (429,500,502,503,504) or retry==rules["retry_limit"]:raise
                        wait=e.headers.get("Retry-After") if e.headers else None
                        if wait and (not wait.isdigit() or int(wait)>60):raise
                        time.sleep(max(2**retry,int(wait) if wait else 0))
                    except (URLError,TimeoutError,ConnectionError):
                        if retry==rules["retry_limit"]:raise
                        time.sleep(2**retry)
                if not isinstance(raw,bytes) or len(raw)>rules["max_response_bytes"]:raise ValueError("invalid response size")
                sha=digest(raw);stamp=now()
                self.db.execute("INSERT OR IGNORE INTO blob VALUES(?,?)",(sha,raw))
                self.db.execute("INSERT INTO pages VALUES(?,?,?,?,?)",(run,seq,url,stamp,sha))
                seq+=1
                return raw,stamp[:10]
            try:
                rows=runner(transport,**params)
                if not isinstance(rows,list) or len(rows)<rules["minimum_records"]:raise ValueError("coverage below minimum")
                prev=self.db.execute("SELECT rows FROM runs WHERE source=? AND scope=? AND params=? AND status='success' ORDER BY finished DESC LIMIT 1",(source,scope,canonical(params))).fetchone()
                if prev and len(rows)<prev[0]*(1-rules["max_drop_fraction"]):raise ValueError("coverage regression")
                self.db.execute("UPDATE runs SET finished=?,status='success',rows=?,output_hash=? WHERE id=?",(now(),len(rows),digest(canonical(rows).encode()),run))
                self.db.execute("INSERT OR REPLACE INTO state VALUES(?,?,?,?)",(source,"active",0,""));self.db.commit()
                print(json.dumps({"source":source,"scope":scope,"run_id":run,"records":len(rows),"response_pages":seq,"mode":"live"}),flush=True)
                return run,rows
            except Exception as exc:
                failures=self.state(source)[1]+1
                quarantine=isinstance(exc,(ValueError,KeyError,TypeError)) or failures>=rules["quarantine_after_failures"]
                reason=type(exc).__name__
                self.db.execute("UPDATE runs SET finished=?,status='failed',error=? WHERE id=?",(now(),reason,run))
                self.db.execute("INSERT OR REPLACE INTO state VALUES(?,?,?,?)",(source,"quarantined" if quarantine else "active",failures,reason))
                self.db.execute("INSERT INTO audit(source,stamp,actor,action,reason) VALUES(?,?,?,?,?)",(source,now(),"collector","quarantine" if quarantine else "failure",reason));self.db.commit()
                raise
        except BaseException:self.db.rollback();raise
    def replay(self,run,runner):
        row=self.db.execute("SELECT params,status,output_hash FROM runs WHERE id=?",(run,)).fetchone()
        if not row or row[1]!="success":raise ValueError("successful completed run required")
        pages=self.db.execute("SELECT p.url,p.stamp,p.hash,b.body FROM pages p JOIN blob b ON p.hash=b.hash WHERE p.run=? ORDER BY p.seq",(run,)).fetchall()
        i=0
        def transport(url):
            nonlocal i
            if i>=len(pages):raise ValueError("replay missing request")
            expected,stamp,sha,raw=pages[i];i+=1
            if url!=expected or digest(raw)!=sha:raise ValueError("replay URL or checksum mismatch")
            return raw,stamp[:10]
        rows=runner(transport,**json.loads(row[0]))
        if i!=len(pages):raise ValueError("replay unused responses")
        return rows,digest(canonical(rows).encode())==row[2]
def run(source,scope,params,runner):
    store=Store()
    try:return store.start(source,scope,params,runner)[1]
    finally:store.close()
def main():
    p=argparse.ArgumentParser();p.add_argument("--store",type=Path)
    sub=p.add_subparsers(dest="command",required=True);sub.add_parser("status")
    for action in ("pause","quarantine","resume"):
        q=sub.add_parser(action);q.add_argument("source");q.add_argument("--actor",required=True);q.add_argument("--reason",required=True)
    q=sub.add_parser("replay");q.add_argument("run_id");q.add_argument("output",type=Path)
    a=p.parse_args();store=Store(a.store)
    try:
        if a.command=="status":
            print(json.dumps([{"source":k,"runtime_status":store.state(k)[0],"git_blocked":k in git_controls(),"failures":store.state(k)[1]} for k in source_config()],indent=2))
        elif a.command=="replay":
            row=store.db.execute("SELECT source FROM runs WHERE id=?",(a.run_id,)).fetchone()
            if not row:raise ValueError("unknown run")
            if row[0] in ("digital-sansad-ls","digital-sansad-rs"):
                from collectors.official_roster_probe import _acquire as runner
            elif row[0]=="prs-mptrack":
                from collectors.prs_activity_probe import acquire as runner
            elif row[0]=="wikidata-positions":
                from collectors.wikidata_identifiers import acquire as runner
            elif row[0] in ("datameet-elections","tcpd-election-archive","in-rolls-eci-results"):
                from collectors.election_source_probe import acquire as runner
            elif row[0] in ("indian-politician-bios","opensanctions","ogd-india"):
                from collectors.enrichment_source_probe import acquire as runner
            else:raise ValueError("no replay converter")
            rows,same=store.replay(a.run_id,runner)
            from collectors.common import write_json
            output=private_path(a.output)
            if output.exists():raise ValueError("replay output exists")
            write_json(output,rows)
            print(json.dumps({"run_id":a.run_id,"records":len(rows),"same_output_hash":same,"network_requests":0,"publication":False}))
        else:store.change(a.source,a.command,a.actor,a.reason)
    finally:store.close()
if __name__=="__main__":main()
