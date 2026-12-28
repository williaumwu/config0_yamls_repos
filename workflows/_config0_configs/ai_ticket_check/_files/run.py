"""Keep the Linear read, the attempt group and the return link in one run."""


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 14400
    workflow.parse.add_required(key="ticket_ref", types="str")
    workflow.parse.add_required(key="linear_set_name", types="str")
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
    workflow.parse.add_required(key="threshold", types="int")
    workflow.parse.add_required(key="adapter", types="str", choices=["claude", "pi"])
    workflow.parse.add_required(key="model", types="str")
    workflow.parse.add_required(key="key_set_name", types="str")
    workflow.parse.add_required(key="review_adapter", types="str", choices=["claude", "pi"])
    workflow.parse.add_required(key="review_model", types="str")
    workflow.parse.add_required(key="review_key_set_name", types="str")
    workflow.add_subworkflow("config0-hub:::aws::ticket_in")
    workflow.add_subworkflow("williaumwu:::config0_yamls_repos::ai_connections_check")
    workflow.add_subworkflow("config0-hub:::aws::ticket_out")
    workflow.init_variables()
    workflow.init_subworkflows()

    ticket = {"task_name": "connections", "linear_set_name": workflow.linear_set_name}
    workflow.ticket_in.insert(display=True, arguments={**ticket, "ticket_ref": workflow.ticket_ref})
    keys = ("hostname", "artifact_prefix", "repository_url", "repository_credential_set_name", "branch",
            "notify_set_name", "app_url", "threshold", "test_hostname", "install_name", "build_command",
            "action_path", "expected", "adapter", "model", "key_set_name",
            "review_adapter", "review_model", "review_key_set_name")
    workflow.ai_connections_check.insert(display=True, arguments={key: workflow.get_attr(key) for key in keys})
    workflow.ticket_out.insert(display=True, arguments=ticket)
    return workflow.get_results()
