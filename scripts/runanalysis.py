import sys
sys.path.append(".")
from app.tasks import analyzecode

if __name__ == "__main__":
    webhookdata = {
        "repository": "your-org/your-repo",
        "branch": "feature/new-feature",
        "commitsha": "abc123def456",
        "prnumber": 42,
        "author": "developer",
        "changedfiles": ["src/main.py", "tests/test_main.py"]
    }
    print("Triggering code analysis...")
    result = analyzecode.delay(webhookdata)
    print(f"Task queued with ID {result.id}")
    print("Waiting for result...")
    try:
        output = result.get(timeout=300)  # 5 minute timeout
        print("Analysis Complete")
        print(f"Scan ID: {output['scanid']}")
        print(f"Status: {output['status']}")
        print(f"Score: {output['score']}/100")
        print(f"Duration: {output['duration']:.2f}s")
    except Exception as e:
        print("Error:", e)
