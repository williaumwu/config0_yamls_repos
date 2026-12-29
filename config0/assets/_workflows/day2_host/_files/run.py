"""Publish one Terraform folder and its host step in the same schedule."""

import json

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="aws_default_region", types="str", tags="tfvar,resource,db,tf_exec_env")
    workflow.parse.add_required(key="vpc_id", types="str", tags="tfvar,resource")
    workflow.add_execgroup("williaumwu:::config0_yamls_repos::day2_group", "tf_execgroup")
    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")
    workflow.parse.add_required(key="hostname", types="str")
    workflow.parse.add_required(key="install_name", types="str")
    workflow.add_execgroup("williaumwu:::config0_yamls_repos::day2_marker", "docker_check")
    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()

    workflow.set_variable("timeout", 600)
    tf = TFConstructor(
        workflow=workflow,
        tf_runtime="terraform:1.10.5",
        provider="aws",
        execgroup_name=workflow.tf_execgroup.name,
        resource_name="day2-host",
        resource_type="security_group",
    )
    tf.include(values={"aws_default_region": workflow.aws_default_region, "vpc_id": workflow.vpc_id})
    tf.output(keys=["sg_id"])
    workflow.tf_executor.insert(display=True, **tf.get())
    workflow.wait_all()
    workflow.add_groups_to_host(
        display=True,
        human_description="Write the replay marker on the Docker host",
        env_vars=json.dumps({"METHOD": "create", "ANS_VAR_exec_ymls": "marker.yml"}),
        workspace_id=workflow.random_id(size=10),
        automation_phase="validation",
        hostname=workflow.hostname,
        install_name=workflow.install_name,
        groups=[workflow.docker_check.name],
    )
    return workflow.get_results()
