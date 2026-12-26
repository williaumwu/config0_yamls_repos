"""Publish one Terraform folder and its host step in the same schedule."""

import json

from config0_publisher.terraform import TFConstructor


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="aws_default_region", types="str", tags="tfvar,resource,db,tf_exec_env")
    stack.parse.add_required(key="vpc_id", types="str", tags="tfvar,resource")
    stack.add_execgroup("williaumwu:::config0_yamls_repos::day2_group", "tf_execgroup")
    stack.add_substack("config0-hub:::config0_core::tf_executor")
    stack.parse.add_required(key="hostname", types="str")
    stack.parse.add_required(key="install_name", types="str")
    stack.add_execgroup("williaumwu:::config0_yamls_repos::day2_marker", "docker_check")
    stack.init_variables()
    stack.init_execgroups()
    stack.init_substacks()

    stack.set_variable("timeout", 600)
    tf = TFConstructor(
        stack=stack,
        tf_runtime="terraform:1.10.5",
        provider="aws",
        execgroup_name=stack.tf_execgroup.name,
        resource_name="day2-host",
        resource_type="security_group",
    )
    tf.include(values={"aws_default_region": stack.aws_default_region, "vpc_id": stack.vpc_id})
    tf.output(keys=["sg_id"])
    stack.tf_executor.insert(display=True, **tf.get())
    stack.wait_all()
    stack.add_groups_to_host(
        display=True,
        human_description="Write the replay marker on the Docker host",
        env_vars=json.dumps({"METHOD": "create", "ANS_VAR_exec_ymls": "marker.yml"}),
        workspace_id=stack.random_id(size=10),
        automation_phase="validation",
        hostname=stack.hostname,
        install_name=stack.install_name,
        groups=[stack.docker_check.name],
    )
    return stack.get_results()
