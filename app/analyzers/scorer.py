from app.config import get_settings

settings = get_settings()

class QualityScorer:
    def calculate_scores(self, sonardata: dict, securitydata: dict, coveragedata: dict):
        # Security Score: 35%
        security_score = self.calculate_security_score(securitydata)
        # Code Quality Score: 30%
        quality_score = self.calculate_quality_score(sonardata)
        # Coverage: 25%
        coverage_score = coveragedata.get("line_coverage", 0)
        # Documentation: 10%
        documentation_score = self.calculate_documentation_score(sonardata)
        totalscore = (
            security_score * 0.35 +
            quality_score * 0.30 +
            coverage_score * 0.25 +
            documentation_score * 0.10
        )
        recommendations = self.generate_recommendations(securitydata, sonardata, coveragedata, totalscore)
        return {
            "totalscore": round(totalscore, 2),
            "securityscore": round(security_score, 2),
            "qualityscore": round(quality_score, 2),
            "coveragescore": round(coverage_score, 2),
            "documentationscore": round(documentation_score, 2),
            "recommendations": recommendations
        }

    def calculate_security_score(self, securitydata: dict):
        if securitydata.get("status") != "success":
            return 50  # Neutral score if scan failed
        critical = securitydata.get("critical", 0)
        high = securitydata.get("high", 0)
        medium = securitydata.get("medium", 0)
        score = 100
        score -= critical * 20
        score -= high * 10
        score -= medium * 5
        return max(0, score)

    def calculate_quality_score(self, sonardata: dict):
        if sonardata.get("status") != "success":
            return 50
        score = 100
        complexity = sonardata.get("complexity", 0)
        duplication = sonardata.get("duplication", 0)
        codesmells = sonardata.get("codesmells", 0)
        if complexity > settings.max_complexity:
            score -= (complexity - settings.max_complexity) * 2
        if duplication > settings.max_duplication:
            score -= (duplication - settings.max_duplication) * 3
        score -= min(codesmells * 2, 30)  # Cap smells penalty
        return max(0, score)

    def calculate_documentation_score(self, sonardata: dict):
        # Simplified: real implementation would parse docstrings
        return 75

    def generate_recommendations(self, securitydata: dict, sonardata: dict, coveragedata: dict, totalscore: float):
        recommendations = []
        # Security
        if securitydata.get("critical", 0) > 0:
            recommendations.append(f"CRITICAL: Fix {securitydata['critical']} critical security vulnerabilities immediately.")
        if securitydata.get("high", 0) > 0:
            recommendations.append(f"Fix {securitydata['high']} high-severity security issues before merge.")
        # Coverage
        coverage = coveragedata.get("line_coverage", 0)
        if coverage < settings.min_test_coverage:
            recommendations.append(f"Increase test coverage from {coverage} to at least {settings.min_test_coverage} by adding {settings.min_test_coverage - coverage:.1f}% more tests.")
        # Complexity
        complexity = sonardata.get("complexity", 0)
        if complexity > settings.max_complexity:
            recommendations.append(f"Reduce code complexity (current: {complexity}, max: {settings.max_complexity}).")
        # Duplication
        duplication = sonardata.get("duplication", 0)
        if duplication > settings.max_duplication:
            recommendations.append(f"Reduce code duplication from {duplication}% to below {settings.max_duplication}%.")

        if not recommendations:
            recommendations.append("Code quality meets all standards. Great work!")
        return " ".join(recommendations)
