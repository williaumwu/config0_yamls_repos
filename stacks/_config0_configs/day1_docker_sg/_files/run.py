"""Story 07. The Docker host needs outbound SSM and package access only."""

from config0_publisher.terraform import TFConstructor


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="aws_default_region", types="str", tags="tfvar,resource,db,tf_exec_env")
    stack.parse.add_required(key="vpc_id", types="str", tags="tfvar,resource")
    stack.add_execgroup("williaumwu:::config0_yamls_repos::day1_docker_sg", "tf_execgroup")
    stack.add_substack("config0-hub:::config0_core::tf_executor")
    stack.init_variables()
    stack.init_execgroups()
    stack.init_substacks()

    stack.set_variable("timeout", 600)
    tf = TFConstructor(
        stack=stack,
        provider="aws",
        execgroup_name=stack.tf_execgroup.name,
        resource_name="day1-docker",
        resource_type="security_group",
    )
    tf.include(values={"aws_default_region": stack.aws_default_region, "vpc_id": stack.vpc_id})
    tf.output(keys=["sg_id"])
    stack.tf_executor.insert(display=True, **tf.get())
    return stack.get_results()
