
import json
import subprocess
import sys

def test_counting_cli(sample_count_job, tmp_path):
    file_path = tmp_path / "sample_count_job.json"
    file_path.write_text(
                         json.dumps(sample_count_job),
                         encoding = "utf-8")
    completed = subprocess.run([sys.executable, "-m", "evidence_route.demo", "--job-file", str(file_path)],
                               capture_output=True,
                               text=True,
                               check=True)
    result = json.loads(completed.stdout)
    assert result["counts"] == {"dog": 1}
    
    


