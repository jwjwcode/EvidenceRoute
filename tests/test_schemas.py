import pytest
from pydantic import ValidationError
from evidence_route.schemas import InspectionJob, Evidence, Finding, Report, ObjectCountingSpec, SopCheckSpec, TaskRequest, ObjectCountingResult

@pytest.mark.parametrize("status,evidence_ids,human_review,accepted",
    [
        ("uncertain", [], True, True),
        ("uncertain", ["ev-001"], True, True),
        ("uncertain", [], False, False),
        ("pass", [], False, False),
        ("fail", [], False, False),
        ("pass", ["ev-001"], False, True),
        ("fail", ["ev-001"], False, True),
        ("unknown", ["ev-001"], True, False),
    ],)
def test_finding_rules(status, evidence_ids, human_review, accepted):
    data = {
        "step_id": "step-001",
        "status": status,
        "evidence_ids": evidence_ids,
        "rationale": "Test rationale",
        "requires_human_review": human_review}
    if accepted:
        finding = Finding(**data)
        assert finding.status == status
        assert finding.evidence_ids == evidence_ids
        assert finding.requires_human_review == human_review
    else:
        with pytest.raises(ValidationError):
            Finding(**data)

@pytest.mark.parametrize("start, end",
                          [(0, 10), (15, 5), (10, 20), (-1,2), (5, 5)])
def test_evidence_time_range(evidence, start, end):
    data = evidence.model_dump()
    data["start_seconds"] = start
    data["end_seconds"] = end
    if start >= 0 and end >= 0 and start < end:
        ev = Evidence(**data)
        assert ev.start_seconds == start
        assert ev.end_seconds == end
    else:
        with pytest.raises(ValidationError):
            Evidence(**data)

@pytest.mark.parametrize("field, value", 
                         [("max_cost_usd", -1), 
                          ("max_latency_seconds", -1), 
                          ("max_latency_seconds", 0)])
def test_inspection_job_cost_latency(job, field, value):
    data = job.model_dump()
    data[field] = value
    with pytest.raises(ValidationError):
        InspectionJob(**data)

def make_report_data(evidence):
    finding = Finding(
        step_id="step-001",
        status="pass",
        evidence_ids=[evidence.evidence_id],
        rationale="Synthetic finding for schema tests",
        requires_human_review=False,
    )

    return {
        "schema_version": "0.1",
        "job_id": "job-001",
        "findings": [finding],
        "input_hash": "test-input-hash",
        "tool_name": "test-tool",
        "tool_version": "0.1.0",
        "evidence": [evidence],
        "cost_usd": 0.0,
        "latency_ms": 0.0,
    }

def test_report_accepts_evidence(evidence):
    data = make_report_data(evidence)
    report = Report(**data)
    assert report.evidence[0].evidence_id == evidence.evidence_id

def test_report_rejects_missing_evidence(evidence):
    data = make_report_data(evidence)
    data["evidence"] = []
    with pytest.raises(ValidationError):
        Report(**data)

def test_object_counting_spec_reject_sop():
    with pytest.raises(ValueError):
        spec = ObjectCountingSpec(
        type="object-counting",
        target_objects=["cattle"],
        sop_steps=["unexpected SOP step"],)

def test_sop_check_spec_reject_object():
    with pytest.raises(ValueError):
        spec = SopCheckSpec(
            type = "sop-check",
            sop_steps= ["check"],
            target_objects = ["cattle"],
        )

def test_task_request_accept_object_counting():
    task = TaskRequest(schema_version="0.1",
                      job_id="job-002",
                      media_uri="example_img.jpg",
                      max_cost_usd=100,
                      max_latency_seconds=0.1,
                        media_type='image',
                        task_spec= dict(type="object-counting",
                                        target_objects=["cattle", "goat"])
    )
    assert isinstance(task.task_spec, ObjectCountingSpec)
    assert task.task_spec.target_objects == ["cattle", "goat"]

def test_request_accept_sop_check():
    task = TaskRequest(schema_version="0.1",
                      job_id="job-002",
                      media_uri="example.mp4",
                      max_cost_usd=100,
                      max_latency_seconds=0.1,
                        media_type='video',
                        task_spec= dict(type="sop-check",
                                        sop_steps=["check tiexie", "check train"])
    )    
    assert isinstance(task.task_spec, SopCheckSpec)
    assert task.task_spec.sop_steps == ["check tiexie", "check train"]

def test_task_request_rejects_unknown_task_type():
    with pytest.raises(ValidationError):
        task = TaskRequest(schema_version="0.1",
                      job_id="job-002",
                      media_uri="example.mp4",
                      max_cost_usd=100,
                      max_latency_seconds=0.1,
                        media_type='video',
                        task_spec= dict(type="unknown-task", sop_steps=["check tiexie", "check train"]))



@pytest.mark.parametrize("blank", ["", "   "])
def test_sop_check_rejects_blank_step(blank):
    with pytest.raises(ValidationError):
        SopCheckSpec(
            type="sop-check",
            sop_steps=["check train", blank],
        )


@pytest.mark.parametrize("blank", ["", "   "])
def test_object_counting_rejects_blank_target(blank):
    with pytest.raises(ValidationError):
        ObjectCountingSpec(
            type="object-counting",
            target_objects=["cattle", blank],
        )

@pytest.mark.parametrize("result", [{"cattle":-1, "sheep":5}, {"cattle":0.5, "sheep":0}])
def test_count_result_is_reject_negative_number(result):
    with pytest.raises(ValueError):
        ObjectCountingResult(counts=result)


    
@pytest.mark.parametrize("result", [{"cattle":0, "sheep":5}, {"cattle":2, "sheep":3}, None])
def test_count_result_accept__count_number_or_none(result):
    count_result=ObjectCountingResult(counts=result)
    assert isinstance(count_result, ObjectCountingResult)
    assert count_result.counts == result