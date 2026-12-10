
import json
import subprocess
import sys
import pytest

@pytest.mark.parametrize("target_objects, expected",
                         [(["dog"], {"dog":1}),
                          (["cattle"], {"cattle":1}),
                          (["cattle", "goat"], {"cattle":1, "goat":1}),
                          (["elephant"], {"elephant":0})],
                          ids=[
                              "dog",
                              "cattle",
                              "cattle and goat",
                              "elephant"
                               ]     
                        )
def test_counting_cli(sample_count_job, tmp_path, target_objects, expected):
    sample_count_job["task_spec"]["target_objects"] = target_objects
    file_path = tmp_path / "sample_count_job.json"
    file_path.write_text(
                         json.dumps(sample_count_job),
                         encoding = "utf-8")
    completed = subprocess.run([sys.executable, "-m", "evidence_route.demo", "--job-file", str(file_path)],
                               capture_output=True,
                               text=True,
                               check=True)
    result = json.loads(completed.stdout)
    assert result["counts"] == expected
    
    


