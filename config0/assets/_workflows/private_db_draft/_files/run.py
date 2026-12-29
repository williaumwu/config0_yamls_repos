"""Local candidate for a scanned pilot workflow. Keep both orders in one run."""

def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 7200
    workflow.parse.add_required(key="call_name", types="str")
    workflow.parse.add_required(key="submission", types="dict")
    workflow.add_subworkflow("config0-hub:::aws::agent_submit")
    workflow.add_script("williaumwu:::config0_yamls_repos::consume-private-db", "consumer")
    workflow.init_variables()
    workflow.init_subworkflows()
    workflow.init_scripts()
    workflow.agent_submit.insert(display=True, arguments={**workflow.submission, "call_name":workflow.call_name},
                                 human_description="Draft a private database")
    workflow.consumer.run(display=True, retries=1, timeout=600, env_vars={"CALL_NAME":workflow.call_name},
                          human_description="Read the private database template and record the result")
    return workflow.get_results()
