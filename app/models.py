from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Text, Boolean
from sqlalchemy.sql import func
from app.database import Base

class ScanResult(Base):
    __tablename__ = "scanresults"
    id = Column(Integer, primary_key=True, index=True)
    scanid = Column(String, unique=True, index=True, nullable=False)
    repository = Column(String, index=True, nullable=False)
    branch = Column(String, nullable=False)
    commitsha = Column(String, nullable=False)
    prnumber = Column(Integer, nullable=True)
    totalscore = Column(Float, nullable=False)
    securityscore = Column(Float, nullable=False)
    qualityscore = Column(Float, nullable=False)
    coveragescore = Column(Float, nullable=False)
    documentationscore = Column(Float, nullable=False)
    status = Column(String, nullable=False)  # pass, conditional, blocked
    isapproved = Column(Boolean, default=False)
    findings = Column(JSON, nullable=True)
    recommendations = Column(Text, nullable=True)
    author = Column(String, nullable=False)
    scanduration = Column(Float, nullable=True)  # in seconds
    createdat = Column(DateTime(timezone=True), server_default=func.now())
    updatedat = Column(DateTime(timezone=True), onupdate=func.now())

class ComplianceReport(Base):
    __tablename__ = "compliancereports"
    id = Column(Integer, primary_key=True, index=True)
    reportid = Column(String, unique=True, index=True, nullable=False)
    reporttype = Column(String, nullable=False)  # weekly, monthly, audit
    periodstart = Column(DateTime(timezone=True), nullable=False)
    periodend = Column(DateTime(timezone=True), nullable=False)
    totalscans = Column(Integer, nullable=False)
    passedscans = Column(Integer, nullable=False)
    blockedscans = Column(Integer, nullable=False)
    avgqualityscore = Column(Float, nullable=False)
    criticalvulnerabilities = Column(Integer, nullable=False)
    highvulnerabilities = Column(Integer, nullable=False)
    complianceviolations = Column(JSON, nullable=True)
    reportdata = Column(JSON, nullable=True)
    confluencepageurl = Column(String, nullable=True)
    createdat = Column(DateTime(timezone=True), server_default=func.now())
