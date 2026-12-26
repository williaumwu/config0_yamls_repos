"""Story 06. One public server with evidence from two Input Variables sets."""

from shlex import quote

from config0_publisher.terraform import TFConstructor


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="aws_default_region", types="str", tags="tfvar,resource,db,tf_exec_env")
    stack.parse.add_required(key="hostname", types="str", tags="tfvar,db")
    stack.parse.add_required(key="instance_type", types="str", tags="tfvar,db")
    stack.parse.add_required(key="associate_public_ip_address", types="bool", tags="tfvar")
    stack.parse.add_required(key="subnet_ids", types="str")
    stack.parse.add_required(key="sg_id", types="str", tags="tfvar,db")
    stack.parse.add_required(key="instance_profile_name", types="str", tags="tfvar")
    stack.parse.add_required(key="managed_tag_key", types="str", tags="tfvar,db")
    stack.parse.add_required(key="managed_tag_value", types="str", tags="tfvar,db")
    stack.add_execgroup("williaumwu:::config0_yamls_repos::day1_server", "tf_execgroup")
    stack.add_substack("config0-hub:::config0_core::tf_executor")
    stack.init_variables()
    stack.init_execgroups()
    stack.init_substacks()

    stack.set_variable("timeout", 600)
    stack.set_variable("subnet_id", stack.to_list(stack.subnet_ids)[0], tags="tfvar,db", types="str")
    stack.set_variable("run_marker", stack.inputvars["run_marker"], tags="tfvar", types="str")
    tf = TFConstructor(
        stack=stack,
        tf_runtime="terraform:1.10.5",
        provider="aws",
        execgroup_name=stack.tf_execgroup.name,
        resource_name=stack.hostname,
        resource_type="server",
        ssm_obj={"TF_VAR_day1_secret": quote(stack.inputvars["day1_secret"])},
    )
    tf.include(values={"aws_default_region": stack.aws_default_region, "hostname": stack.hostname})
    tf.include(keys=["account_id", "region", "instance_id", "instance_profile",
                     "managed_tag_key", "managed_tag_value"])
    tf.output(keys=["instance_id", "private_ip", "public_ip"])
    stack.tf_executor.insert(display=True, **tf.get())
    return stack.get_results()
