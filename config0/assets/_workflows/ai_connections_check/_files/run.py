"""One changed branch, a person's approval and two reads of the same draft."""

import json


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 14400
    workflow.parse.add_required(key="hostname", types="str")
    workflow.parse.add_required(key="test_hostname", types="str")
    workflow.parse.add_required(key="install_name", types="str")
    workflow.parse.add_required(key="build_command", types="str")
    workflow.parse.add_required(key="action_path", types="str")
    workflow.parse.add_required(key="expected", types="str")
    workflow.parse.add_required(key="artifact_prefix", types="str")
    workflow.parse.add_required(key="repository_url", types="str")
    workflow.parse.add_required(key="repository_credential_set_name", types="str")
    workflow.parse.add_required(key="branch", types="str")
    workflow.parse.add_required(key="notify_set_name", types="str")
    workflow.parse.add_required(key="app_url", types="str")
    workflow.parse.add_required(key="adapter", types="str", choices=["claude", "pi"])
    workflow.parse.add_required(key="model", types="str")
    workflow.parse.add_required(key="key_set_name", types="str")
    workflow.parse.add_required(key="review_adapter", types="str", choices=["claude", "pi"])
    workflow.parse.add_required(key="review_model", types="str")
    workflow.parse.add_required(key="review_key_set_name", types="str")
    workflow.parse.add_optional(key="threshold", types="int", default=7)
    workflow.add_subworkflow("config0-hub:::aws::agent_call")
    workflow.add_subworkflow("config0-hub:::aws::check_build")
    workflow.add_subworkflow("config0-hub:::aws::notify_before")
    workflow.add_subworkflow("config0-hub:::aws::agent_ask")
    workflow.add_subworkflow("config0-hub:::aws::check_build_story")
    workflow.add_subworkflow("config0-hub:::aws::draft_pr")
    workflow.init_variables()
    workflow.init_subworkflows()

    repo = {"repository_url": workflow.repository_url, "branch": workflow.branch,
            "repository_credential_set_name": workflow.repository_credential_set_name}
    ticket = workflow.run_store.get(["tickets", "connections"])
    turns, budget = 20, 1
    workflow.run_store.set(["work_task", "connections"], ticket["text"])
    brief = "Attempt 1 of 1.\n\n" + ticket["text"]
    group = workflow.create_attempt_group(task="connections", max_attempts=1, brief=brief)
    notice = {"notify_set_name": workflow.notify_set_name, "app_url": workflow.app_url}
    attempt = {"attempt_group_id": group["_id"], "attempt": 1}
    call = {**repo, **attempt, "hostname": workflow.hostname, "artifact_prefix": workflow.artifact_prefix,
            "max_turns": turns, "max_budget_usd": budget, "writes_evaluated": "no"}
    workflow.agent_call.insert(display=True, arguments={
        **call, "call_name": "connections-1", "call": "work",
        "adapter": workflow.adapter, "model": workflow.model, "key_set_name": workflow.key_set_name,
        "task_schema": json.dumps({"type": "object", "required": ["summary"],
                                    "properties": {"summary": {"type": "string"}}})})
    workflow.check_build.insert(display=True, arguments={
        **attempt, "task_name": "connections", "check_name": "build",
        "build_command": workflow.build_command, "build_artifact": "app.pyz",
        "repository_url": workflow.repository_url, "repository_credential_set_name": workflow.repository_credential_set_name})
    review = {**call, "adapter": workflow.review_adapter, "model": workflow.review_model,
              "key_set_name": workflow.review_key_set_name,
              "task_name": "connections", "check_names": json.dumps(["build"]),
              "task_schema": json.dumps({"type": "object", "required": ["score", "findings"], "properties": {
                  "score": {"type": "integer", "minimum": 0, "maximum": 3},
                  "findings": {"type": "array", "items": {"type": "string"}}}})}
    # Both judges read the ticket and the build head from the run store after check_build settles.
    judge = ("Compare git show -s --format=%H HEAD with the build head. Report both in findings. "
             "On the 0 to 3 scale return 1 for a match, 0 otherwise.")
    workflow.agent_call.insert(display=True, arguments={
        **review, "call_name": "connections-1-judge", "call": "judge", "area": "build", "task": judge})
    workflow.agent_call.insert(display=True, arguments={
        **review, "call_name": "connections-1-review", "call": "review", "judge_areas": json.dumps(["build"]),
        "task": judge + " Include the build verdict."})
    ask = {**attempt, "interactive": "yes", "threshold": workflow.threshold, "answer_wait_seconds": 1800}
    workflow.notify_before.insert(display=True, arguments={**notice, **ask, "before": "ask"})
    workflow.agent_ask.insert(display=True, arguments=ask)
    workflow.check_build_story.insert(display=True, arguments={
        "task_name": "connections", "build_check_name": "build", "check_name": "reverse",
        "hostname": workflow.test_hostname, "install_name": workflow.install_name,
        "action_path": workflow.action_path, "expected": workflow.expected})
    workflow.notify_before.insert(display=True, arguments={**notice, "before": "interactive", "answer_wait_seconds": 900})
    workflow.add_interactive_order(message="Open the draft pull request?", timeout=900,
                                   reference=f"{workflow.repository_url}/tree/{group['attempt_branch']}")
    for _ in range(2):
        workflow.draft_pr.insert(display=True, arguments={**repo, "task_name": "connections"})
    return workflow.get_results()
