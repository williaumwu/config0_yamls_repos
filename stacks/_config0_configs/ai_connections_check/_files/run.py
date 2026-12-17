"""One changed branch, a person's approval and two reads of the same draft."""

import json


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="hostname", types="str")
    stack.parse.add_required(key="test_hostname", types="str")
    stack.parse.add_required(key="install_name", types="str")
    stack.parse.add_required(key="s3_bucket_output", types="str")
    stack.parse.add_required(key="action_path", types="str")
    stack.parse.add_required(key="expected", types="str")
    stack.parse.add_required(key="artifact_prefix", types="str")
    stack.parse.add_required(key="repository_url", types="str")
    stack.parse.add_required(key="repository_credential_set_name", types="str")
    stack.parse.add_required(key="branch", types="str")
    stack.parse.add_required(key="notify_set_name", types="str")
    stack.parse.add_required(key="app_url", types="str")
    stack.parse.add_optional(key="threshold", types="int", default=7)
    stack.parse.add_optional(key="run_timeout", types="int", default=14400)
    stack.add_substack("config0-hub:::aws::agent_call")
    stack.add_substack("config0-hub:::aws::check_codebuild")
    stack.add_substack("config0-hub:::aws::notify_before")
    stack.add_substack("config0-hub:::aws::agent_ask")
    stack.add_substack("config0-hub:::aws::check_build_story")
    stack.add_substack("config0-hub:::aws::draft_pr")
    stack.init_variables()
    stack.init_substacks()

    repo = {"repository_url": stack.repository_url, "branch": stack.branch,
            "repository_credential_set_name": stack.repository_credential_set_name}
    ticket = stack.run_store.get(["tickets", "connections"])
    group = stack.create_attempt_group(task="connections", max_attempts=1, brief=ticket["text"])
    notice = {"notify_set_name": stack.notify_set_name, "app_url": stack.app_url}
    stack.notify_before.insert(display=True, arguments={**notice, "before": "interactive", "answer_wait_seconds": 3600})
    stack.add_interactive_order(message=f"Configure CodeBuild CI for {group['attempt_branch']} before approval.",
                                timeout=3600)
    attempt = {"attempt_group_id": group["_id"], "attempt": 1}
    call = {**repo, **attempt, "hostname": stack.hostname, "artifact_prefix": stack.artifact_prefix,
            "max_turns": 20, "max_budget_usd": 1, "writes_evaluated": "no"}
    stack.agent_call.insert(display=True, arguments={
        **call, "call_name": "connections-1", "call": "work", "model": "haiku",
        "key_set_name": "CLAUDE_CODE_OAUTH_TOKEN",
        "task_schema": json.dumps({"type": "object", "required": ["summary"],
                                    "properties": {"summary": {"type": "string"}}})})
    stack.check_codebuild.insert(display=True, arguments={
        **attempt, "task_name": "connections", "check_name": "ci", "codebuild_name": "ai-connections",
        "repository_url": stack.repository_url, "repository_credential_set_name": stack.repository_credential_set_name})
    review = {**call, "adapter": "pi", "model": "openai/gpt-5.4-mini", "key_set_name": "OPENAI_API_KEY",
              "task_name": "connections", "check_names": json.dumps(["ci"]),
              "task_schema": json.dumps({"type": "object", "required": ["score", "findings"], "properties": {
                  "score": {"type": "integer", "minimum": 0, "maximum": 3},
                  "findings": {"type": "array", "items": {"type": "string"}}}})}
    stack.agent_call.insert(display=True, arguments={
        **review, "call_name": "connections-1-judge", "call": "judge", "area": "build",
        "task": "Score the CI result from 0 to 3. Cite the tested head and build status in findings."})
    stack.agent_call.insert(display=True, arguments={
        **review, "call_name": "connections-1-review", "call": "review", "judge_areas": json.dumps(["build"]),
        "task": "Score from 0 to 3. Compare the judge's findings with the CI result and explain any mismatch."})
    ask = {**attempt, "interactive": "yes", "threshold": stack.threshold, "answer_wait_seconds": 1800}
    stack.notify_before.insert(display=True, arguments={**notice, **ask, "before": "ask"})
    stack.agent_ask.insert(display=True, arguments=ask)
    stack.check_build_story.insert(display=True, arguments={
        "task_name": "connections", "build_check_name": "ci", "check_name": "reverse",
        "hostname": stack.test_hostname, "install_name": stack.install_name, "s3_bucket_output": stack.s3_bucket_output,
        "action_path": stack.action_path, "expected": stack.expected})
    stack.notify_before.insert(display=True, arguments={**notice, "before": "interactive", "answer_wait_seconds": 900})
    stack.add_interactive_order(message="Open the draft pull request?", timeout=900,
                                reference=f"{stack.repository_url}/tree/{group['attempt_branch']}")
    for _ in range(2):
        stack.draft_pr.insert(display=True, arguments={**repo, "task_name": "connections"})
    return stack.get_results()
