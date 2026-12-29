"""Run the Forth checker on the worker without a model or a server."""


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_optional(key="attempt_source", types="str", default="")
    workflow.add_script("williaumwu:::config0_yamls_repos::forth-start-check", "checker")
    workflow.init_variables()
    workflow.init_scripts()
    workflow.checker.run(display=True, timeout=300, human_description="Check Forth startup on the worker",
                         env_vars={"ATTEMPT_SOURCE": workflow.get_attr("attempt_source") or ""})
    return workflow.get_results()
