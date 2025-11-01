from celery import Celery
from app.config import get_settings
from app.database import SessionLocal
from app.models import ScanResult
from app.analyzers.sonarqube import SonarQubeAnalyzer
from app.analyzers.banditscanner import BanditScanner
from app.analyzers.coverage import CoverageAnalyzer
from app.analyzers.scorer import QualityScorer
from app.integrations.github import GitHubIntegration
from app.integrations.slack import SlackNotifier
from app.utils.githelper import clonerepository
import time, uuid, logging

settings = get_settings()
logger = logging.getLogger(__name__)

celeryapp = Celery("qualitypulse", broker=settings.redis_url, backend=settings.redis_url)
celeryapp.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=50,
)

@celeryapp.task(name="analyzecode", bind=True)
def analyzecode(self, webhookdata: dict):
    scanid = str(uuid.uuid4())
    starttime = time.time()
    logger.info(f"Starting analysis {scanid} for {webhookdata['repository']}")
    try:
        repopath = clonerepository(webhookdata['repository'], webhookdata['branch'], webhookdata['commitsha'])
        sonarquberesult = runsonarqubeanalysis.delay(repopath, scanid)
        banditresult = runsecurityscan.delay(repopath, scanid)
        coverageresult = runcoverageanalysis.delay(repopath, scanid)
        sonardata = sonarquberesult.get(timeout=120)
        securitydata = banditresult.get(timeout=120)
        coveragedata = coverageresult.get(timeout=120)
        scorer = QualityScorer()
        qualityscores = scorer.calculate_scores(sonardata, securitydata, coveragedata)
        totalscore = qualityscores["totalscore"]
        if totalscore >= settings.min_quality_score:
            status = "pass"
        elif totalscore >= 70:
            status = "conditional"
        else:
            status = "blocked"
        db = SessionLocal()
        scanresult = ScanResult(
            scanid=scanid,
            repository=webhookdata["repository"],
            branch=webhookdata["branch"],
            commitsha=webhookdata["commitsha"],
            prnumber=webhookdata.get("prnumber"),
            totalscore=totalscore,
            securityscore=qualityscores["securityscore"],
            qualityscore=qualityscores["qualityscore"],
            coveragescore=qualityscores["coveragescore"],
            documentationscore=qualityscores["documentationscore"],
            status=status,
            isapproved=(status == "pass"),
            findings={"security": securitydata, "quality": sonardata, "coverage": coveragedata},
            recommendations=qualityscores["recommendations"],
            author=webhookdata["author"],
            scanduration=time.time() - starttime,
        )
        db.add(scanresult)
        db.commit()
        db.refresh(scanresult)
        db.close()
        if webhookdata.get("prnumber"):
            github = GitHubIntegration()
            github.updateprstatus(webhookdata["repository"], webhookdata["commitsha"], status, totalscore, f"http://dashboard.qualitypulse.com/scans/{scanid}")
            github.postprcomment(webhookdata["repository"], webhookdata["prnumber"], scanresult.findings, totalscore, status)
        slack = SlackNotifier()
        slack.sendscannotification(webhookdata["repository"], webhookdata["branch"], webhookdata["author"], totalscore, status, f"http://dashboard.qualitypulse.com/scans/{scanid}")
        logger.info(f"Completed analysis {scanid} with score {totalscore}")
        return {"scanid": scanid, "status": status, "score": totalscore, "duration": time.time() - starttime}
    except Exception as e:
        logger.error(f"Analysis failed for {scanid}: {str(e)}")
        raise self.retry(exc=e, countdown=60, max_retries=3)

@celeryapp.task(name="runsonarqubeanalysis")
def runsonarqubeanalysis(repopath: str, scanid: str):
    analyzer = SonarQubeAnalyzer()
    return analyzer.analyze(repopath, scanid)

@celeryapp.task(name="runsecurityscan")
def runsecurityscan(repopath: str, scanid: str):
    scanner = BanditScanner()
    return scanner.scan(repopath, scanid)

@celeryapp.task(name="runcoverageanalysis")
def runcoverageanalysis(repopath: str, scanid: str):
    analyzer = CoverageAnalyzer()
    return analyzer.analyze(repopath, scanid)
