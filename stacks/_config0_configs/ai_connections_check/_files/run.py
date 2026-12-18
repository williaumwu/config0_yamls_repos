"""One changed branch, a person's approval and two reads of the same draft."""

import json


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="hostname", types="str")
    stack.parse.add_required(key="test_hostname", types="str")
    stack.parse.add_required(key="install_name", types="str")
    stack.parse.add_required(key="build_command", types="str")
    stack.parse.add_required(key="action_path", types="str")
    stack.parse.add_required(key="expected", types="str")
    stack.parse.add_required(key="artifact_prefix", types="str")
    stack.parse.add_required(key="repository_url", types="str")
    stack.parse.add_required(key="repository_credential_set_name", types="str")
    stack.parse.add_required(key="branch", types="str")
    stack.parse.add_required(key="notify_set_name", types="str")
    stack.parse.add_required(key="app_url", types="str")
    stack.parse.add_required(key="adapter", types="str", choices=["claude", "pi"])
    stack.parse.add_required(key="model", types="str")
    stack.parse.add_required(key="key_set_name", types="str")
    stack.parse.add_required(key="review_adapter", types="str", choices=["claude", "pi"])
    stack.parse.add_required(key="review_model", types="str")
    stack.parse.add_required(key="review_key_set_name", types="str")
    stack.parse.add_optional(key="threshold", types="int", default=7)
    stack.parse.add_optional(key="run_timeout", types="int", default=14400)
    stack.add_substack("config0-hub:::aws::agent_call")
    stack.add_substack("config0-hub:::aws::check_build")
    stack.add_substack("config0-hub:::aws::notify_before")
    stack.add_substack("config0-hub:::aws::agent_ask")
    stack.add_substack("config0-hub:::aws::check_build_story")
    stack.add_substack("config0-hub:::aws::draft_pr")
    stack.init_variables()
    stack.init_substacks()

    repo = {"repository_url": stack.repository_url, "branch": stack.branch,
            "repository_credential_set_name": stack.repository_credential_set_name}
    ticket = stack.run_store.get(["tickets", "connections"])
    turns, budget = 20, 1
    stack.run_store.set(["work_task", "connections"], ticket["text"])
    brief = "Attempt 1 of 1.\n\n" + ticket["text"]
    group = stack.create_attempt_group(task="connections", max_attempts=1, brief=brief)
    notice = {"notify_set_name": stack.notify_set_name, "app_url": stack.app_url}
    attempt = {"attempt_group_id": group["_id"], "attempt": 1}
    call = {**repo, **attempt, "hostname": stack.hostname, "artifact_prefix": stack.artifact_prefix,
            "max_turns": turns, "max_budget_usd": budget, "writes_evaluated": "no"}
    stack.agent_call.insert(display=True, arguments={
        **call, "call_name": "connections-1", "call": "work",
        "adapter": stack.adapter, "model": stack.model, "key_set_name": stack.key_set_name,
        "task_schema": json.dumps({"type": "object", "required": ["summary"],
                                    "properties": {"summary": {"type": "string"}}})})
    stack.check_build.insert(display=True, arguments={
        **attempt, "task_name": "connections", "check_name": "build",
        "build_command": stack.build_command, "build_artifact": "app.pyz",
        "repository_url": stack.repository_url, "repository_credential_set_name": stack.repository_credential_set_name})
    review = {**call, "adapter": stack.review_adapter, "model": stack.review_model,
              "key_set_name": stack.review_key_set_name,
              "task_name": "connections", "check_names": json.dumps(["build"]),
              "task_schema": json.dumps({"type": "object", "required": ["score", "findings"], "properties": {
                  "score": {"type": "integer", "minimum": 0, "maximum": 3},
                  "findings": {"type": "array", "items": {"type": "string"}}}})}
    # Both judges read the ticket and the build head from the run store after check_build settles.
    judge = ("Use the builder's ticket as requirements only. Compare HEAD with the passed build's head. "
             "Inspect git show --format=fuller --stat --patch HEAD and the file named in the ticket. "
             "Verify the requested change is present and accurate. A build alone proves no edit. "
             "Return an integer score from 0 to 3 and findings citing the tested head and file evidence. "
             "Score 0 and explain any mismatch or unverified change.")
    stack.agent_call.insert(display=True, arguments={
        **review, "call_name": "connections-1-judge", "call": "judge", "area": "build", "task": judge})
    stack.agent_call.insert(display=True, arguments={
        **review, "call_name": "connections-1-review", "call": "review", "judge_areas": json.dumps(["build"]),
        "task": judge + " Decide independently. Check the build judge's claims and explain any disagreement in findings."})
    ask = {**attempt, "interactive": "yes", "threshold": stack.threshold, "answer_wait_seconds": 1800}
    stack.notify_before.insert(display=True, arguments={**notice, **ask, "before": "ask"})
    stack.agent_ask.insert(display=True, arguments=ask)
    stack.check_build_story.insert(display=True, arguments={
        "task_name": "connections", "build_check_name": "build", "check_name": "reverse",
        "hostname": stack.test_hostname, "install_name": stack.install_name,
        "action_path": stack.action_path, "expected": stack.expected})
    stack.notify_before.insert(display=True, arguments={**notice, "before": "interactive", "answer_wait_seconds": 900})
    stack.add_interactive_order(message="Open the draft pull request?", timeout=900,
                                reference=f"{stack.repository_url}/tree/{group['attempt_branch']}")
    for _ in range(2):
        stack.draft_pr.insert(display=True, arguments={**repo, "task_name": "connections"})
    return stack.get_results()
