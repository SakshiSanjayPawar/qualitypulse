from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class ScanStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

class QualityStatus(str, Enum):
    PASS = "pass"
    CONDITIONAL = "conditional"
    BLOCKED = "blocked"

class WebhookPayload(BaseModel):
    repository: str
    branch: str
    commitsha: str
    prnumber: Optional[int] = None
    author: str
    changedfiles: List[str]

class SecurityFinding(BaseModel):
    severity: str
    ruleid: str
    description: str
    filepath: str
    linenumber: int
    recommendation: str

class QualityFinding(BaseModel):
    type: str
    severity: str
    description: str
    filepath: str
    linenumber: Optional[int] = None
    metricvalue: Optional[float] = None

class CoverageFinding(BaseModel):
    filepath: str
    linecoverage: float
    branchcoverage: float
    uncoveredlines: List[int]

class AnalysisResult(BaseModel):
    analyzer: str
    status: str
    findings: List[Dict[str, Any]]
    score: float
    duration: float

class ScanResultResponse(BaseModel):
    scanid: str
    repository: str
    branch: str
    commitsha: str
    prnumber: Optional[int]
    totalscore: float
    securityscore: float
    qualityscore: float
    coveragescore: float
    documentationscore: float
    status: QualityStatus
    isapproved: bool
    securityfindings: List[SecurityFinding]
    qualityfindings: List[QualityFinding]
    coveragefindings: List[CoverageFinding]
    recommendations: str
    scanduration: float
    createdat: datetime

    class Config:
        from_attributes = True
