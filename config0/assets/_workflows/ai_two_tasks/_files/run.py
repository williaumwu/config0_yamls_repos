"""Run several tasks' attempts side by side on one existing agent server."""

import json

SHARED = ("task_schema", "acceptance_schema", "max_attempts", "adapter", "model", "key_set_name", "hostname",
          "repository_url", "branch", "repository_credential_set_name", "max_turns", "max_budget_usd",
          "artifact_prefix", "phase2complete_timeout")


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 7200
    # A JSON list of {"task_name", "task", "result_selector"}.
    workflow.parse.add_required(key="tasks", types="str")
    workflow.parse.add_required(key="task_schema", types="str")
    workflow.parse.add_required(key="acceptance_schema", types="str")
    workflow.parse.add_required(key="max_attempts", types="int")
    workflow.parse.add_required(key="adapter", types="str", choices=["claude", "pi"])
    workflow.parse.add_required(key="model", types="str")
    workflow.parse.add_required(key="key_set_name", types="str")
    workflow.parse.add_required(key="hostname", types="str")
    workflow.parse.add_required(key="repository_url", types="str")
    workflow.parse.add_required(key="branch", types="str")
    workflow.parse.add_required(key="repository_credential_set_name", types="str")
    workflow.parse.add_required(key="max_turns", types="int")
    workflow.parse.add_required(key="max_budget_usd", types="float")
    workflow.parse.add_required(key="artifact_prefix", types="str")
    workflow.parse.add_required(key="phase2complete_timeout", types="int")
    workflow.add_subworkflow("config0-hub:::aws::agent_attempts")
    workflow.init_variables()
    workflow.init_subworkflows()

    shared = {key: workflow.get_attr(key) for key in SHARED}
    workflow.set_parallel()
    for task in json.loads(workflow.tasks):
        workflow.agent_attempts.insert(display=True, arguments={**shared, **task},
                                       human_description=f'Attempts of "{task["task_name"]}"')
    workflow.unset_parallel()
    return workflow.get_results()
