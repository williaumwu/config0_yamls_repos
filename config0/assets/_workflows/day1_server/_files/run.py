"""Story 06. One public server with evidence from two Input Variables sets."""

from shlex import quote

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="aws_default_region", types="str", tags="tfvar,resource,db,tf_exec_env")
    workflow.parse.add_required(key="hostname", types="str", tags="tfvar,db")
    workflow.parse.add_required(key="instance_type", types="str", tags="tfvar,db")
    workflow.parse.add_required(key="associate_public_ip_address", types="bool", tags="tfvar")
    workflow.parse.add_required(key="subnet_ids", types="str")
    workflow.parse.add_required(key="sg_id", types="str", tags="tfvar,db")
    workflow.parse.add_required(key="instance_profile_name", types="str", tags="tfvar")
    workflow.parse.add_required(key="managed_tag_key", types="str", tags="tfvar,db")
    workflow.parse.add_required(key="managed_tag_value", types="str", tags="tfvar,db")
    workflow.add_execgroup("williaumwu:::config0_yamls_repos::day1_server", "tf_execgroup")
    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")
    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()

    workflow.set_variable("timeout", 600)
    workflow.set_variable("subnet_id", workflow.to_list(workflow.subnet_ids)[0], tags="tfvar,db", types="str")
    workflow.set_variable("run_marker", workflow.inputvars["run_marker"], tags="tfvar", types="str")
    tf = TFConstructor(
        workflow=workflow,
        tf_runtime="terraform:1.10.5",
        provider="aws",
        execgroup_name=workflow.tf_execgroup.name,
        resource_name=workflow.hostname,
        resource_type="server",
        ssm_obj={"TF_VAR_day1_secret": quote(workflow.inputvars["day1_secret"])},
    )
    tf.include(values={"aws_default_region": workflow.aws_default_region, "hostname": workflow.hostname})
    tf.include(keys=["account_id", "region", "instance_id", "instance_profile",
                     "managed_tag_key", "managed_tag_value"])
    tf.output(keys=["instance_id", "private_ip", "public_ip"])
    workflow.tf_executor.insert(display=True, **tf.get())
    return workflow.get_results()
