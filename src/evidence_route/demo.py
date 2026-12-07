

#import

import argparse
import json
from evidence_route.fake_tool import run_fake_inspection, fake_detect, count_detection
from evidence_route.schemas import InspectionJob, TaskRequest, SopCheckSpec, ObjectCountingSpec, ObjectCountingResult
                                                  

def demo() -> None:
    #argparse
    parser = argparse.ArgumentParser(description="Run a fake inspection job and generate a report.")
    parser.add_argument("--job-file", required=True, help="Path to the JSON file containing the job definition.")

    #read json file
    args = parser.parse_args()
    with open(args.job_file, "r", encoding="utf-8") as f:
        job_data = json.load(f)

    if "task_spec" in job_data:
        request = TaskRequest(**job_data)
        if isinstance(request.task_spec, ObjectCountingSpec):
            detections = fake_detect()
            target_objects = request.task_spec.target_objects
            _, counts = count_detection(detections, target_objects, threshold=0.5)
            print(ObjectCountingResult(counts=counts).model_dump_json(indent=2))
            return
        job = InspectionJob(
            schema_version=request.schema_version,
            job_id=request.job_id,
            media_uri=request.media_uri,
            max_cost_usd=request.max_cost_usd,
            max_latency_seconds=request.max_latency_seconds,
            sop_steps=request.task_spec.sop_steps,
        )

    else:
        job = InspectionJob(**job_data)
    #run the job
    report = run_fake_inspection(job)

    #output the report
    print(json.dumps(report.model_dump(mode="json"), indent=2))


if __name__ == "__main__":
    demo()

