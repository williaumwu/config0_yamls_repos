"""CodeBuild fail-fast integration workflow.

One tf_executor order whose execgroup fails at ``plan`` on a precondition
that is always false. The config sets ``timeout`` (T, default 900): above 800
the publisher routes the order to the engine's CodeBuild target, so this
proves a CodeBuild build that dies in its first seconds fails the order
within about a minute, and that each retry is a real build. No AWS resource
is created.
"""

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    workflow = newWorkflow(workflowargs)

    workflow.parse.add_required(key="failfast_name",
                                types="str")

    # the order's timeout T; above 800 the publisher picks CodeBuild
    workflow.parse.add_optional(key="timeout",
                                default=900,
                                types="int")

    workflow.parse.add_optional(key="aws_default_region",
                                default="ap-northeast-1",
                                tags="tfvar,db,resource,tf_exec_env",
                                types="str")

    workflow.add_execgroup("williaumwu:::config0_yamls_repos::codebuild_failfast",
                           "tf_execgroup")

    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")

    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()

    tf = TFConstructor(workflow=workflow,
                       execgroup_name=workflow.tf_execgroup.name,
                       provider="aws",
                       tf_runtime="tofu:1.13.11",
                       resource_name=workflow.failfast_name,
                       resource_type="terraform_data")

    tf.include(values={
        "aws_default_region": workflow.aws_default_region,
        "name": workflow.failfast_name
    })

    workflow.tf_executor.insert(display=True,
                                **tf.get())

    return workflow.get_results()
