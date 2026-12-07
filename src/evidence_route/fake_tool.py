from evidence_route.schemas import Finding, Report, InspectionJob, Evidence
import hashlib
import json

def run_fake_inspection(job: InspectionJob) -> Report:
    normalized_input = json.dumps(
                                  job.model_dump(mode="json"),
                                  sort_keys=True,
                                  separators=(",", ":"),
                                  ensure_ascii=True,
                                  allow_nan=False,
)
    input_hash = hashlib.sha256(normalized_input.encode("utf-8")).hexdigest()

    findings = []
    for index, step in enumerate(job.sop_steps, start=1):
        finding = Finding(
            step_id=f"step-{index:03d}",
            status="uncertain",
            evidence_ids=[],
            rationale=f"fake tool did not inspect media for step: {step}.",
            requires_human_review=True
        )
        findings.append(finding)


    return Report(
        schema_version=job.schema_version,
        job_id=job.job_id,
        findings=findings,
        input_hash=input_hash,
        tool_name="fake_tool",
        tool_version="0.1.0",
        evidence=[],
        cost_usd=0.0,
        latency_ms=1.0)

def fake_detect() -> list[dict[str, str|float]]:
    detections = [
    {"label": "dog",    "score": 0.99}, 
    {"label": "cattle", "score": 0.90}, 
    {"label": "goat",   "score": 0.50}, 
    {"label": "cattle", "score": 0.49}, 
    ]
    return detections

def count_detection(detections:list[dict], target_objects:list, threshold:float) -> tuple[list[int],dict[str,int]]:
    """ example input: detections = [
    {"label": "dog",    "score": 0.99}, 
    {"label": "cattle", "score": 0.90}, 
    {"label": "goat",   "score": 0.50}, 
    {"label": "cattle", "score": 0.49}, 
    ]
    target_objects = ["cattle", "goat"]
    output: counts == {"cattle": 1, "goat": 1}, counted_index=[1,2]"""

    counted_index = []
    counts = {}
    for target_object in target_objects:
        counts[target_object] = 0
    for ind,detection in enumerate(detections):
        if detection["label"] in target_objects and detection["score"] >= threshold:
            counted_index.append(ind)
            counts[detection["label"]] += 1
    return counted_index, counts



