"""Run the Forth checker on the worker without a model or a server."""


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_optional(key="attempt_source", types="str", default="")
    stack.add_script("williaumwu:::config0_yamls_repos::forth-start-check", "checker")
    stack.init_variables()
    stack.init_scripts()
    stack.checker.run(display=True, timeout=300, human_description="Check Forth startup on the worker",
                      env_vars={"ATTEMPT_SOURCE": stack.get_attr("attempt_source") or ""})
    return stack.get_results()
