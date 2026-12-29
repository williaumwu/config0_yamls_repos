"""Story 07. The Docker host needs outbound SSM and package access only."""

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="aws_default_region", types="str", tags="tfvar,resource,db,tf_exec_env")
    workflow.parse.add_required(key="vpc_id", types="str", tags="tfvar,resource")
    workflow.add_execgroup("williaumwu:::config0_yamls_repos::day1_docker_sg", "tf_execgroup")
    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")
    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()

    workflow.set_variable("timeout", 600)
    tf = TFConstructor(
        workflow=workflow,
        provider="aws",
        execgroup_name=workflow.tf_execgroup.name,
        resource_name="day1-docker",
        resource_type="security_group",
    )
    tf.include(values={"aws_default_region": workflow.aws_default_region, "vpc_id": workflow.vpc_id})
    tf.output(keys=["sg_id"])
    workflow.tf_executor.insert(display=True, **tf.get())
    return workflow.get_results()
