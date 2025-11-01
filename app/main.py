from fastapi import FastAPI, Request, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
import hmac, hashlib, logging
from app.config import get_settings
from app.database import get_db, init_db
from app.models import ScanResult, ComplianceReport
from app.schemas import WebhookPayload, ScanResultResponse, QualityStatus
from app.tasks import analyzecode
from typing import List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
settings = get_settings()

app = FastAPI(
    title="QualityPulse API",
    description="Automated Code Quality Enforcement Platform",
    version="1.0.0",
)

@app.on_event("startup")
async def startup_event():
    init_db()
    logger.info("QualityPulse API started successfully")

@app.get("/")
async def root():
    return {"status": "healthy", "service": "QualityPulse", "version": "1.0.0"}

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/health")
async def healthcheck():
    return {"status": "ok", "database": "connected", "redis": "connected", "celery": "running"}

def verify_github_signature(payload_body: bytes, signature: str) -> bool:
    if not signature:
        return False
    expected_signature = 'sha256=' + hmac.new(settings.github_webhook_secret.encode(), payload_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected_signature, signature)

@app.post("/webhooks/github")
async def githubwebhook(request: Request, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    signature = request.headers.get("X-Hub-Signature-256")
    payload_body = await request.body()
    if not verify_github_signature(payload_body, signature):
        raise HTTPException(status_code=401, detail="Invalid signature")
    payload = await request.json()
    event_type = request.headers.get("X-GitHub-Event")
    logger.info(f"Received GitHub webhook: {event_type}")
    if event_type == "pull_request":
        action = payload.get("action")
        pr = payload.get("pull_request", {})
        if action in ["opened", "synchronize", "reopened"]:
            webhook_data = {
                "repository": payload.get("repository", {}).get("full_name"),
                "branch": pr.get("head", {}).get("ref"),
                "commitsha": pr.get("head", {}).get("sha"),
                "prnumber": pr.get("number"),
                "author": pr.get("user", {}).get("login"),
                "changedfiles": [f["filename"] for f in pr.get("changed_files", [])],
            }
            task = analyzecode.delay(webhook_data)
            return JSONResponse({"status": "queued", "taskid": task.id, "message": "Code analysis initiated"})
    elif event_type == "push":
        ref = payload.get("ref")
        if ref.startswith("refs/heads/"):
            branch = ref.replace("refs/heads/", "")
            webhook_data = {
                "repository": payload.get("repository", {}).get("full_name"),
                "branch": branch,
                "commitsha": payload.get("after"),
                "prnumber": None,
                "author": payload.get("pusher", {}).get("name"),
                "changedfiles": [],
            }
            task = analyzecode.delay(webhook_data)
            return JSONResponse({"status": "queued", "taskid": task.id, "message": "Code analysis initiated"})
    return JSONResponse({"status": "ignored", "message": f"Event {event_type} not handled"})

@app.post("/webhooks/jenkins")
async def jenkinswebhook(request: Request, background_tasks: BackgroundTasks):
    payload = await request.json()
    webhook_data = {
        "repository": payload.get("repository"),
        "branch": payload.get("branch"),
        "commitsha": payload.get("commit"),
        "prnumber": payload.get("prnumber"),
        "author": payload.get("author"),
        "changedfiles": payload.get("changedfiles", []),
    }
    task = analyzecode.delay(webhook_data)
    return JSONResponse({"status": "queued", "taskid": task.id, "message": "Code analysis initiated"})

@app.get("/scans/{scanid}", response_model=ScanResultResponse)
async def getscanresult(scanid: str, db: Session = Depends(get_db)):
    scan = db.query(ScanResult).filter(ScanResult.scanid == scanid).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    findings = scan.findings or {}
    return ScanResultResponse(
        scanid=scan.scanid,
        repository=scan.repository,
        branch=scan.branch,
        commitsha=scan.commitsha,
        prnumber=scan.prnumber,
        totalscore=scan.totalscore,
        securityscore=scan.securityscore,
        qualityscore=scan.qualityscore,
        coveragescore=scan.coveragescore,
        documentationscore=scan.documentationscore,
        status=QualityStatus(scan.status),
        isapproved=scan.isapproved,
        securityfindings=[],
        qualityfindings=[],
        coveragefindings=[],
        recommendations=scan.recommendations or "",
        scanduration=scan.scanduration or 0,
        createdat=scan.createdat
    )

@app.get("/scans/repository/{repository}")
async def getrepositoryscans(repository: str, limit: int = 10, db: Session = Depends(get_db)):
    scans = db.query(ScanResult).filter(ScanResult.repository == repository).order_by(ScanResult.createdat.desc()).limit(limit).all()
    return {
        "repository": repository,
        "count": len(scans),
        "scans": [
            {
                "scanid": s.scanid,
                "branch": s.branch,
                "totalscore": s.totalscore,
                "status": s.status,
                "createdat": s.createdat
            } for s in scans
        ]
    }

@app.get("/analytics/summary")
async def getanalyticssummary(db: Session = Depends(get_db)):
    from sqlalchemy import func
    totalscans = db.query(func.count(ScanResult.id)).scalar()
    avgscore = db.query(func.avg(ScanResult.totalscore)).scalar()
    passedscans = db.query(func.count(ScanResult.id)).filter(ScanResult.status == "pass").scalar()
    blockedscans = db.query(func.count(ScanResult.id)).filter(ScanResult.status == "blocked").scalar()
    return {
        "totalscans": totalscans or 0,
        "averagescore": round(avgscore or 0, 2),
        "passedscans": passedscans or 0,
        "blockedscans": blockedscans or 0,
        "passrate": round((passedscans or 0) / (totalscans or 1) * 100, 2) if totalscans else 0
    }

@app.get("/reports/compliance")
async def getcompliancereports(limit: int = 10, db: Session = Depends(get_db)):
    reports = db.query(ComplianceReport).order_by(ComplianceReport.createdat.desc()).limit(limit).all()
    return {
        "count": len(reports),
        "reports": [
            {
                "reportid": r.reportid,
                "reporttype": r.reporttype,
                "periodstart": r.periodstart,
                "periodend": r.periodend,
                "avgqualityscore": r.avgqualityscore,
                "confluencepageurl": r.confluencepageurl
            } for r in reports
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.api_host, port=settings.api_port, workers=settings.workers, reload=True)
