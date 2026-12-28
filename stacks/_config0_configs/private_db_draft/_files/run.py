"""Local candidate for a scanned pilot stack. Keep both orders in one run."""

def run(stackargs):
    stack = newStack(stackargs)
    stack.archive.run_timeout = 7200
    stack.parse.add_required(key="call_name", types="str")
    stack.parse.add_required(key="submission", types="dict")
    stack.add_substack("config0-hub:::aws::agent_submit")
    stack.add_script("williaumwu:::config0_yamls_repos::consume-private-db", "consumer")
    stack.init_variables()
    stack.init_substacks()
    stack.init_scripts()
    stack.agent_submit.insert(display=True, arguments={**stack.submission, "call_name":stack.call_name},
                              human_description="Draft a private database")
    stack.consumer.run(display=True, retries=1, timeout=600, env_vars={"CALL_NAME":stack.call_name},
                       human_description="Read the private database template and record the result")
    return stack.get_results()
