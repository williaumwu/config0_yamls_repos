"""Only the repair uses a model. The two checks read commits on the same server."""

import re


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="aws_default_region", types="str")
    stack.parse.add_required(key="subnet_id", types="str")
    stack.parse.add_required(key="artifact_prefix", types="str")
    stack.parse.add_required(key="branch", types="str")
    stack.parse.add_required(key="plant_commit", types="str")
    stack.parse.add_required(key="public_subnet", types="bool")
    stack.add_substack("config0-hub:::aws::agent_server")
    stack.add_substack("williaumwu:::config0_yamls_repos::day2_check")
    stack.add_substack("config0-hub:::aws::agent_attempts")
    stack.add_substack("config0-hub:::config0_core::delete_resource")
    stack.init_variables()
    stack.init_substacks()

    if not re.fullmatch("[0-9a-f]{40}", stack.plant_commit):
        raise ValueError("Prepare must pin the planted commit")
    hostname = f"ai-{stack.run_id.replace('_', '-')}"
    stack.agent_server.insert(display=True, arguments={
        "jobs": ["server"], "lifetime": "per_run", "hostname": hostname,
        "subnet_id": stack.subnet_id, "public_subnet": stack.public_subnet,
        "aws_default_region": stack.aws_default_region, "artifact_prefix": stack.artifact_prefix,
        "key_set_names": "CLAUDE_CODE_OAUTH_TOKEN,ACCEPTANCE_REPO_TOKEN",
    })
    stack.wait_all()

    check = {"branch": stack.branch, "plant_commit": stack.plant_commit}
    stack.day2_check.insert(display=True, arguments={**check, "stage": "plant"})
    stack.wait_all()
    stack.agent_attempts.insert(display=True, arguments={
        "hostname": hostname, "artifact_prefix": stack.artifact_prefix,
        "repository_url": "https://github.com/williaumwu/config0-ai-workflows-acceptance",
        "repository_credential_set_name": "ACCEPTANCE_REPO_TOKEN", "branch": stack.branch,
        "adapter": "claude", "model": "haiku", "key_set_name": "CLAUDE_CODE_OAUTH_TOKEN",
        "max_attempts": 1, "max_turns": 10, "max_budget_usd": 1.0, "phase2complete_timeout": 900,
        "task_name": "repair", "result_selector": "repair_group",
        "task": "Attempt 1 failed in day2/main.tf: reference to undeclared input variable mesage. "
                "Replace only var.mesage with var.message in that file. Do not commit. Summarize the fix.",
        "task_schema": '{"type":"object","properties":{"summary":{"type":"string","minLength":1}},'
                       '"required":["summary"],"additionalProperties":false}',
    })
    stack.wait_all()
    stack.day2_check.insert(display=True, arguments={**check, "stage": "repair"})
    stack.wait_all()
    stack.delete_resource.insert(display=True, arguments={
        "resource_type": "server", "hostname": hostname, "must_exists": "true",
    })
    return stack.get_results()
