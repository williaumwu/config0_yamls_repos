"""Run several tasks' attempts side by side on one existing agent server."""

import json

SHARED = ("task_schema", "acceptance_schema", "max_attempts", "adapter", "model", "key_set_name", "hostname",
          "repository_url", "branch", "repository_credential_set_name", "max_turns", "max_budget_usd",
          "artifact_prefix", "phase2complete_timeout")


def run(stackargs):
    stack = newStack(stackargs)
    stack.archive.run_timeout = 7200
    # A JSON list of {"task_name", "task", "result_selector"}.
    stack.parse.add_required(key="tasks", types="str")
    stack.parse.add_required(key="task_schema", types="str")
    stack.parse.add_required(key="acceptance_schema", types="str")
    stack.parse.add_required(key="max_attempts", types="int")
    stack.parse.add_required(key="adapter", types="str", choices=["claude", "pi"])
    stack.parse.add_required(key="model", types="str")
    stack.parse.add_required(key="key_set_name", types="str")
    stack.parse.add_required(key="hostname", types="str")
    stack.parse.add_required(key="repository_url", types="str")
    stack.parse.add_required(key="branch", types="str")
    stack.parse.add_required(key="repository_credential_set_name", types="str")
    stack.parse.add_required(key="max_turns", types="int")
    stack.parse.add_required(key="max_budget_usd", types="float")
    stack.parse.add_required(key="artifact_prefix", types="str")
    stack.parse.add_required(key="phase2complete_timeout", types="int")
    stack.add_substack("config0-hub:::aws::agent_attempts")
    stack.init_variables()
    stack.init_substacks()

    shared = {key: stack.get_attr(key) for key in SHARED}
    stack.set_parallel()
    for task in json.loads(stack.tasks):
        stack.agent_attempts.insert(display=True, arguments={**shared, **task},
                                    human_description=f'Attempts of "{task["task_name"]}"')
    stack.unset_parallel()
    return stack.get_results()
