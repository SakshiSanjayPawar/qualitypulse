import subprocess
import xml.etree.ElementTree as ET
import os

class CoverageAnalyzer:
    def analyze(self, repo_path: str, scan_id: str):
        coverage_file = f"tmp/coverage_{scan_id}.xml"
        pytest_command = [
            "pytest", "--cov=.", f"--cov-report=xml:{coverage_file}", "--cov-report=term", repo_path
        ]
        try:
            result = subprocess.run(pytest_command, cwd=repo_path, capture_output=True, text=True, timeout=180)
            if os.path.exists(coverage_file):
                tree = ET.parse(coverage_file)
                root = tree.getroot()
                line_rate = float(root.get("line-rate", 0)) * 100
                branch_rate = float(root.get("branch-rate", 0)) * 100
                file_coverage = []
                for package in root.findall("packages/package"):
                    for classelem in package.findall("classes/class"):
                        filename = classelem.get("filename")
                        file_line_rate = float(classelem.get("line-rate", 0)) * 100
                        file_coverage.append({"file": filename, "coverage": file_line_rate})
                os.remove(coverage_file)
                return {
                    "status": "success",
                    "line_coverage": round(line_rate, 2),
                    "branch_coverage": round(branch_rate, 2),
                    "file_coverage": file_coverage,
                    "tests_passed": result.returncode == 0
                }
            else:
                return {
                    "status": "notests",
                    "line_coverage": 0,
                    "branch_coverage": 0,
                    "file_coverage": [],
                    "tests_passed": False
                }
        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "message": "Coverage analysis timed out",
                "line_coverage": 0
            }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e),
                "line_coverage": 0
            }
