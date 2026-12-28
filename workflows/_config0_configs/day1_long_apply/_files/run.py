"""Use the engine_timeout fixture's time provider with a longer successful apply."""

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="timeout", types="int")
    workflow.parse.add_required(key="aws_default_region", tags="tfvar,db,resource,tf_exec_env", types="str")
    workflow.add_execgroup("williaumwu:::config0_yamls_repos::day1_long_apply", "tf_execgroup")
    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")
    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()

    tf = TFConstructor(
        workflow=workflow,
        tf_runtime="terraform:1.10.5",
        execgroup_name=workflow.tf_execgroup.name,
        provider="aws",
        resource_name="day1-long-apply",
        resource_type="time_sleep",
    )
    tf.include(values={"aws_default_region": workflow.aws_default_region, "name": "day1-long-apply"})
    workflow.tf_executor.insert(display=True, **tf.get())
    return workflow.get_results()
