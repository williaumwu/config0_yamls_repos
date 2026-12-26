"""Use the engine_timeout fixture's time provider with a longer successful apply."""

from config0_publisher.terraform import TFConstructor


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="timeout", types="int")
    stack.parse.add_required(key="aws_default_region", tags="tfvar,db,resource,tf_exec_env", types="str")
    stack.add_execgroup("williaumwu:::config0_yamls_repos::day1_long_apply", "tf_execgroup")
    stack.add_substack("config0-hub:::config0_core::tf_executor")
    stack.init_variables()
    stack.init_execgroups()
    stack.init_substacks()

    tf = TFConstructor(
        stack=stack,
        tf_runtime="terraform:1.10.5",
        execgroup_name=stack.tf_execgroup.name,
        provider="aws",
        resource_name="day1-long-apply",
        resource_type="time_sleep",
    )
    tf.include(values={"aws_default_region": stack.aws_default_region, "name": "day1-long-apply"})
    stack.tf_executor.insert(display=True, **tf.get())
    return stack.get_results()
