"""Only the repair uses a model. The two checks read commits on the same server."""

import re


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="aws_default_region", types="str")
    workflow.parse.add_required(key="subnet_id", types="str")
    workflow.parse.add_required(key="artifact_prefix", types="str")
    workflow.parse.add_required(key="branch", types="str")
    workflow.parse.add_required(key="plant_commit", types="str")
    workflow.parse.add_required(key="public_subnet", types="bool")
    workflow.add_subworkflow("config0-hub:::aws::agent_server")
    workflow.add_subworkflow("williaumwu:::config0_yamls_repos::day2_check")
    workflow.add_subworkflow("config0-hub:::aws::agent_attempts")
    workflow.add_subworkflow("config0-hub:::config0_core::delete_resource")
    workflow.init_variables()
    workflow.init_subworkflows()

    if not re.fullmatch("[0-9a-f]{40}", workflow.plant_commit):
        raise ValueError("Prepare must pin the planted commit")
    hostname = f"ai-{workflow.run_id.replace('_', '-')}"
    workflow.agent_server.insert(display=True, arguments={
        "jobs": ["server"], "lifetime": "per_run", "hostname": hostname,
        "subnet_id": workflow.subnet_id, "public_subnet": workflow.public_subnet,
        "aws_default_region": workflow.aws_default_region, "artifact_prefix": workflow.artifact_prefix,
        "key_set_names": "CLAUDE_CODE_OAUTH_TOKEN,ACCEPTANCE_REPO_TOKEN",
    })
    workflow.wait_all()

    check = {"branch": workflow.branch, "plant_commit": workflow.plant_commit}
    workflow.day2_check.insert(display=True, arguments={**check, "stage": "plant"})
    workflow.wait_all()
    workflow.agent_attempts.insert(display=True, arguments={
        "hostname": hostname, "artifact_prefix": workflow.artifact_prefix,
        "repository_url": "https://github.com/williaumwu/config0-ai-workflows-acceptance",
        "repository_credential_set_name": "ACCEPTANCE_REPO_TOKEN", "branch": workflow.branch,
        "adapter": "claude", "model": "haiku", "key_set_name": "CLAUDE_CODE_OAUTH_TOKEN",
        "max_attempts": 1, "max_turns": 10, "max_budget_usd": 1.0, "phase2complete_timeout": 900,
        "task_name": "repair", "result_selector": "repair_group",
        "task": "Attempt 1 failed in day2/main.tf: reference to undeclared input variable mesage. "
                "Replace only var.mesage with var.message in that file. Do not commit. Summarize the fix.",
        "task_schema": '{"type":"object","properties":{"summary":{"type":"string","minLength":1}},'
                       '"required":["summary"],"additionalProperties":false}',
    })
    workflow.wait_all()
    workflow.day2_check.insert(display=True, arguments={**check, "stage": "repair"})
    workflow.wait_all()
    workflow.delete_resource.insert(display=True, arguments={
        "resource_type": "server", "hostname": hostname, "must_exists": "true",
    })
    return workflow.get_results()
