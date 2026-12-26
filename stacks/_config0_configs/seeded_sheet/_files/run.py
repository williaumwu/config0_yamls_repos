"""Run the paired spreadsheet task, then check the accepted commit even after a score of ten."""

import json


def run(stackargs):
    stack = newStack(stackargs)
    # 3 x (6 calls x (2700 + 600 margin + 600 evaluation) + 1800 answer) = 75600 s, then the server.
    stack.archive.run_timeout = 86400
    stack.parse.add_required(key="aws_default_region", types="str", tags="per_run")
    stack.parse.add_required(key="subnet_id", types="str", tags="per_run")
    stack.parse.add_required(key="public_subnet", types="bool", tags="per_run")
    stack.parse.add_required(key="repository_url", types="str", tags="per_run")
    stack.parse.add_required(key="branch", types="str", tags="per_run")
    stack.parse.add_required(key="repository_credential_set_name", types="str", tags="per_run")
    stack.parse.add_required(key="artifact_prefix", types="str", tags="per_run")
    stack.parse.add_required(key="adapter", types="str", tags="per_run")
    stack.parse.add_required(key="model", types="str", tags="per_run")
    stack.parse.add_required(key="key_set_name", types="str", tags="per_run")
    stack.parse.add_required(key="review_adapter", types="str", tags="per_run")
    stack.parse.add_required(key="review_model", types="str", tags="per_run")
    stack.parse.add_required(key="review_key_set_name", types="str", tags="per_run")
    stack.parse.add_required(key="task_name", types="str", tags="per_run")
    stack.parse.add_required(key="result_selector", types="str", tags="per_run")
    stack.parse.add_required(key="threshold", types="int", tags="per_run")
    stack.parse.add_required(key="max_attempts", types="int", tags="per_run")
    stack.parse.add_required(key="interactive", types="str", tags="per_run")
    stack.parse.add_required(key="answer_wait_seconds", types="int", tags="per_run")
    stack.parse.add_required(key="max_turns", types="int", tags="per_run")
    stack.parse.add_required(key="max_budget_usd", types="float", tags="per_run")
    stack.parse.add_required(key="phase2complete_timeout", types="int", tags="per_run")
    stack.parse.add_required(key="task_schema", types="str", tags="per_run")
    stack.parse.add_required(key="task", types="str", tags="per_run")
    stack.parse.add_required(key="judges", types="str", tags="per_run")
    stack.parse.add_required(key="final_judge_task", types="str", tags="per_run")
    stack.parse.add_required(key="checks", types="str")
    stack.add_substack("config0-hub:::aws::ai_task_per_run")
    stack.add_script("config0-hub:::aws::require-ai-checks", "gate")
    stack.init_variables()
    stack.init_substacks()
    stack.init_scripts()

    checks = json.loads(stack.checks)
    for check in checks:
        if check["stack"] == "config0-hub:::aws::check_app_code":
            check["arguments"].update(hostname="ai-" + stack.run_id.replace("_", "-"),
                                      repository_url=stack.repository_url,
                                      repository_credential_set_name=stack.repository_credential_set_name)
    stack.ai_task_per_run.insert(display=True, human_description="Repair the seeded spreadsheet",
                                 arguments={**stack.get_tagged_vars(tag="per_run"), "checks": json.dumps(checks)})
    stack.gate.run(display=True, timeout=120, human_description="Require both checks on the accepted spreadsheet",
                   env_vars={"AI_TASK": stack.task_name, "AI_REQUIRED": json.dumps(["seed-change", "acceptance"])})
    return stack.get_results()
