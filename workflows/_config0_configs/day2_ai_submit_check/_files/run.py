"""Test workflow for CON-131 phase 4 acceptance: submit calls to one per-run agent server,
then read each call's agent_result row in the same run, then remove the server.

Built only from shipped workflows, with agent_submit_per_run's arguments:
  1. config0-hub:::aws::agent_server, jobs [server], lifetime per_run, the exact grants
     (the artifact prefix, the calls' key sets and the repository credential set);
  2. one config0-hub:::aws::agent_submit per call, all to that server's hostname;
  3. one config0-hub:::config0_core::empty_stack per call whose description is
     selector:::<result_selector>::result_ref: the next deterministic order reads the
     call's agent_result row (filter.resource_type agent_result, keys.name the call
     name, must_be_one, scoped to this run) when it fires, as agent_attempts does;
  4. config0-hub:::config0_core::delete_resource of the server row, must_exists.

phase 4's agent_submit_per_run removes the server right after the submit order and
inserts no reader, and a dependent config0.yaml workflow runs in a new run, where the
run-scoped row is filtered out; this workflow supplies the in-run reader.

calls: a JSON list of {"call_name", "adapter", "model", "key_set_name",
"result_selector"}, each optionally with its own "task" (else the workflow's task);
result_selector names a selector in config0.yaml listed on this workflow. A call name
used twice fails at the second call's finalize pass (step 8). max_concurrent, when
set, is the server's daemon slot count (agent_server's tfvar), for the cancel check.
parallel_submits (attempt 2; "parallel" is the runtime's own flag): the submit orders go under one parallel anchor (set_parallel, as
agent_attempts_per_run does), so two calls run at once (step 3) or queue past the
server's slots (step 2). hostname (attempt 2): submit to that existing server (a card
server) instead; no server is created or removed.
"""

import json

SUBMIT_SHARED = (
    "task", "task_schema", "repository_url", "branch", "repository_credential_set_name",
    "max_turns", "max_budget_usd", "artifact_prefix", "phase2complete_timeout",
)
CALL_KEYS = {"call_name", "adapter", "model", "key_set_name", "result_selector"}
CALL_OPTIONAL = {"task"}


def run(workflowargs):

    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 7200

    workflow.parse.add_required(key="subnet_id", types="str")
    workflow.parse.add_required(key="aws_default_region", types="str")
    workflow.parse.add_optional(key="public_subnet", default=False, types="bool")
    workflow.parse.add_required(key="calls", types="str")
    workflow.parse.add_required(key="task", types="str")
    workflow.parse.add_required(key="task_schema", types="str")
    workflow.parse.add_required(key="repository_url", types="str")
    workflow.parse.add_optional(key="branch", default="", types="str")
    workflow.parse.add_optional(key="repository_credential_set_name", types="str")
    workflow.parse.add_required(key="max_turns", types="int")
    workflow.parse.add_required(key="max_budget_usd", types="float")
    workflow.parse.add_required(key="artifact_prefix", types="str")
    workflow.parse.add_optional(key="phase2complete_timeout", default=1800, types="int")
    workflow.parse.add_optional(key="max_concurrent", types="int")
    workflow.parse.add_optional(key="parallel_submits", default=False, types="bool")
    workflow.parse.add_optional(key="hostname", types="str")

    workflow.add_subworkflow("config0-hub:::aws::agent_server")
    workflow.add_subworkflow("williaumwu:::config0_yamls_repos::day2_programs")
    workflow.add_subworkflow("config0-hub:::aws::agent_submit")
    workflow.add_subworkflow("config0-hub:::config0_core::empty_stack")
    workflow.add_subworkflow("config0-hub:::config0_core::delete_resource")

    workflow.init_variables()
    workflow.init_subworkflows()

    calls = json.loads(workflow.calls)
    if not isinstance(calls, list) or not calls:
        raise ValueError("calls must be a non-empty JSON list")
    for call in calls:
        if not CALL_KEYS <= set(call) <= CALL_KEYS | CALL_OPTIONAL:
            raise ValueError(f"each call has {sorted(CALL_KEYS)}, optionally {sorted(CALL_OPTIONAL)}; got {sorted(call)}")

    existing = workflow.get_attr("hostname")
    hostname = existing or f"ai-{workflow.run_id.replace('_', '-')}"

    key_set_names = sorted({call["key_set_name"] for call in calls})
    if workflow.get_attr("repository_credential_set_name"):
        key_set_names.append(workflow.repository_credential_set_name)

    server_arguments = {"jobs": ["server"],
                        "hostname": hostname,
                        "subnet_id": workflow.subnet_id,
                        "public_subnet": workflow.public_subnet,
                        "aws_default_region": workflow.aws_default_region,
                        "artifact_prefix": workflow.artifact_prefix,
                        "key_set_names": ",".join(key_set_names),
                        "lifetime": "per_run"}
    if workflow.get_attr("max_concurrent"):
        server_arguments["max_concurrent"] = workflow.max_concurrent
    if not existing:
        workflow.agent_server.insert(display=True,
                                     arguments=server_arguments,
                                     human_description=f"Create the per-run agent server {hostname}")
        workflow.wait_all()
        workflow.day2_programs.insert(display=True, arguments={})
        workflow.wait_all()

    shared = {key: workflow.get_attr(key) for key in SUBMIT_SHARED if workflow.get_attr(key) is not None}
    if workflow.parallel_submits:
        workflow.set_parallel()
    for call in calls:
        arguments = dict(shared, hostname=hostname, call_name=call["call_name"],
                         adapter=call["adapter"], key_set_name=call["key_set_name"])
        if call["model"]:
            arguments["model"] = call["model"]
        if call.get("task"):
            arguments["task"] = call["task"]
        workflow.agent_submit.insert(display=True,
                                     arguments=arguments,
                                     human_description=f'Submit "{call["call_name"]}" to {hostname}')
    if workflow.parallel_submits:
        workflow.unset_parallel()
    workflow.wait_all()

    for call in calls:
        workflow.empty_stack.insert(display=True,
                                    arguments={"description": f"selector:::{call['result_selector']}::result_ref"},
                                    human_description=f'Read the result of "{call["call_name"]}"')
    workflow.wait_all()

    if existing:
        return workflow.get_results()

    workflow.delete_resource.insert(display=True,
                                    arguments={"resource_type": "server",
                                            "hostname": hostname,
                                            "must_exists": "true"},
                                 human_description=f"Remove the per-run agent server {hostname}")

    return workflow.get_results()
