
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


@pytest.mark.parametrize("task_spec_type, target_objects, max_latency, expected_stderr",
                         [("unknown-task", ["cattle"], 5, " Input should be 'object-counting'"),
                          ("object-counting", [""], 5, "object cannot be empty"),
                          ("object-counting", ["cattle"], -1, "should be greater than 0")                            
                         ],
                         ids=[
                             "unknown task",
                             "empty target",
                             "negative time"
                         ]
        
)
def test_counting_cli_reject_invalid_job(sample_count_job, tmp_path, task_spec_type, target_objects,
                                         max_latency, expected_stderr):
    sample_count_job["task_spec"]["type"] = task_spec_type
    sample_count_job["task_spec"]["target_objects"] = target_objects
    sample_count_job["max_latency_seconds"] = max_latency
    file_path = tmp_path / "sample_job.json"
    file_path.write_text(
        json.dumps(sample_count_job),
        encoding = "utf-8"
    )
    completed = subprocess.run([sys.executable, "-m", "evidence_route.demo", "--job-file", str(file_path)],
                               capture_output=True,
                               text=True,
                               check=False)
    assert completed.returncode !=0
    assert expected_stderr in completed.stderr 



    
    


