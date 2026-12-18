"""Keep the Linear read, the attempt group and the return link in one run."""


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="ticket_ref", types="str")
    stack.parse.add_required(key="linear_set_name", types="str")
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
    stack.parse.add_required(key="threshold", types="int")
    stack.parse.add_required(key="adapter", types="str", choices=["claude", "pi"])
    stack.parse.add_required(key="model", types="str")
    stack.parse.add_required(key="key_set_name", types="str")
    stack.parse.add_required(key="review_adapter", types="str", choices=["claude", "pi"])
    stack.parse.add_required(key="review_model", types="str")
    stack.parse.add_required(key="review_key_set_name", types="str")
    stack.parse.add_optional(key="run_timeout", types="int", default=14400)
    stack.add_substack("config0-hub:::aws::ticket_in")
    stack.add_substack("williaumwu:::config0_yamls_repos::ai_connections_check")
    stack.add_substack("config0-hub:::aws::ticket_out")
    stack.init_variables()
    stack.init_substacks()

    ticket = {"task_name": "connections", "linear_set_name": stack.linear_set_name}
    stack.ticket_in.insert(display=True, arguments={**ticket, "ticket_ref": stack.ticket_ref})
    keys = ("hostname", "artifact_prefix", "repository_url", "repository_credential_set_name", "branch",
            "notify_set_name", "app_url", "threshold", "test_hostname", "install_name", "build_command",
            "action_path", "expected", "adapter", "model", "key_set_name",
            "review_adapter", "review_model", "review_key_set_name")
    stack.ai_connections_check.insert(display=True, arguments={key: stack.get_attr(key) for key in keys})
    stack.ticket_out.insert(display=True, arguments=ticket)
    return stack.get_results()
