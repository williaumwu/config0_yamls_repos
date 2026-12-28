"""Run the seeded spreadsheet task, then check the accepted commit even after a score of ten."""

import json


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    # 3 x (6 calls x (2700 + 600 margin + 600 evaluation) + 1800 answer) = 75600 s, then the server.
    workflow.archive.run_timeout = 86400
    workflow.parse.add_required(key="aws_default_region", types="str", tags="per_run")
    workflow.parse.add_required(key="subnet_id", types="str", tags="per_run")
    workflow.parse.add_required(key="public_subnet", types="bool", tags="per_run")
    workflow.parse.add_required(key="repository_url", types="str", tags="per_run")
    workflow.parse.add_required(key="branch", types="str", tags="per_run")
    workflow.parse.add_required(key="repository_credential_set_name", types="str", tags="per_run")
    workflow.parse.add_required(key="artifact_prefix", types="str", tags="per_run")
    workflow.parse.add_required(key="adapter", types="str", tags="per_run")
    workflow.parse.add_required(key="model", types="str", tags="per_run")
    workflow.parse.add_required(key="key_set_name", types="str", tags="per_run")
    workflow.parse.add_required(key="review_adapter", types="str", tags="per_run")
    workflow.parse.add_required(key="review_model", types="str", tags="per_run")
    workflow.parse.add_required(key="review_key_set_name", types="str", tags="per_run")
    workflow.parse.add_required(key="task_name", types="str", tags="per_run")
    workflow.parse.add_required(key="result_selector", types="str", tags="per_run")
    workflow.parse.add_required(key="threshold", types="int", tags="per_run")
    workflow.parse.add_required(key="max_attempts", types="int", tags="per_run")
    workflow.parse.add_required(key="interactive", types="str", tags="per_run")
    workflow.parse.add_required(key="answer_wait_seconds", types="int", tags="per_run")
    workflow.parse.add_required(key="max_turns", types="int", tags="per_run")
    workflow.parse.add_required(key="max_budget_usd", types="float", tags="per_run")
    workflow.parse.add_required(key="phase2complete_timeout", types="int", tags="per_run")
    workflow.parse.add_required(key="task_schema", types="str", tags="per_run")
    workflow.parse.add_required(key="task", types="str", tags="per_run")
    workflow.parse.add_required(key="judges", types="str", tags="per_run")
    workflow.parse.add_required(key="final_judge_task", types="str", tags="per_run")
    workflow.parse.add_required(key="checks", types="str")
    workflow.add_subworkflow("config0-hub:::aws::ai_task_per_run")
    workflow.add_script("config0-hub:::aws::require-ai-checks", "gate")
    workflow.init_variables()
    workflow.init_subworkflows()
    workflow.init_scripts()

    checks = json.loads(workflow.checks)
    for check in checks:
        if check["workflow"] == "config0-hub:::aws::check_app_code":
            check["arguments"].update(hostname="ai-" + workflow.run_id.replace("_", "-"),
                                      repository_url=workflow.repository_url,
                                      repository_credential_set_name=workflow.repository_credential_set_name)
    workflow.ai_task_per_run.insert(display=True, human_description="Repair the seeded spreadsheet",
                                    arguments={**workflow.get_tagged_vars(tag="per_run"), "checks": json.dumps(checks)})
    workflow.gate.run(display=True, timeout=120, human_description="Require both checks on the accepted spreadsheet",
                      env_vars={"AI_TASK": workflow.task_name, "AI_REQUIRED": json.dumps(["seed-change", "acceptance"])})
    return workflow.get_results()
