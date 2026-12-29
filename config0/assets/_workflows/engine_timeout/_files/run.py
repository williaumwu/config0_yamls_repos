"""CON-66 engine-timeout proof workflow.

One tf_executor order whose execgroup applies a 400 s time_sleep. The config
sets ``timeout`` (T, default 120) so the apply outlives T on the engine's
Lambda target. No AWS resource is created.

Also used by ``codebuild-compute/`` (CON-77): at ``timeout`` 900 the order runs
on CodeBuild, and the ``compute_type`` argument the TFConstructor helper
declares rides to the build as its compute size. This version locks the
``tf_executor`` that declares ``compute_type``.
"""

from config0_publisher.terraform import TFConstructor


def run(workflowargs):
    workflow = newWorkflow(workflowargs)

    workflow.parse.add_required(key="sleep_name",
                                types="str")

    # the order's timeout T; the config sets it, nothing in this workflow clobbers it
    workflow.parse.add_optional(key="timeout",
                                default=120,
                                types="int")

    workflow.parse.add_optional(key="aws_default_region",
                                default="ap-northeast-1",
                                tags="tfvar,db,resource,tf_exec_env",
                                types="str")

    workflow.add_execgroup("williaumwu:::config0_yamls_repos::engine_timeout",
                           "tf_execgroup")

    workflow.add_subworkflow("config0-hub:::config0_core::tf_executor")

    workflow.init_variables()
    workflow.init_execgroups()
    workflow.init_subworkflows()

    tf = TFConstructor(workflow=workflow,
                       execgroup_name=workflow.tf_execgroup.name,
                       provider="aws",
                       tf_runtime="tofu:1.10.6",
                       resource_name=workflow.sleep_name,
                       resource_type="time_sleep")

    tf.include(values={
        "aws_default_region": workflow.aws_default_region,
        "name": workflow.sleep_name
    })

    workflow.tf_executor.insert(display=True,
                                **tf.get())

    return workflow.get_results()
