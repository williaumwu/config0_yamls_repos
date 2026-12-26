"""Test stack for user story 20, Cancel of a run (CON-140).

Three kinds of work run side by side, and more orders wait behind them, so one Cancel of
the run shows what each kind does:
  1. config0-hub:::aws::agent_server, jobs [server], lifetime per_run, then a wait;
  2. under one parallel anchor:
     - Terraform (the execgroup run_cancel_check): one SSM parameter behind a 5 minute
       time_sleep, on the engine's Lambda target;
     - CodeBuild (the execgroup run_cancel_check_build): a build that sleeps 8 minutes,
       framed as the build order of config0-hub:::aws::aws-lambda-python-codebuild. It
       creates nothing and records no resource row;
     - config0-hub:::aws::agent_attempts: one task on that server. Attempt n+1 and the
       order that reads the task's result are queued behind attempt n;
  3. a wait, then two config0-hub:::config0_core::empty_stack orders;
  4. config0-hub:::config0_core::delete_resource of the server row, must_exists.

Cancelled, the Terraform and the CodeBuild order finish and are finalized, the AI work
order is stopped, and nothing that was queued starts, so the server stays until Remove
Run Workflow. Not cancelled, the run ends completed and removes its server.
"""

import hashlib
import json
import os

from config0_publisher.terraform import TFConstructor

# What agent_attempts takes unchanged from this stack.
ATTEMPTS_ARGUMENTS = (
    "task_name", "task", "result_selector", "max_attempts", "task_schema",
    "adapter", "model", "key_set_name", "repository_url", "branch",
    "repository_credential_set_name", "max_turns", "max_budget_usd",
    "artifact_prefix", "phase2complete_timeout",
)

# The build sleeps 480 s. The order waits for the build plus its queue time.
BUILD_TIMEOUT = 900
BUILD_ORDER_TIMEOUT = BUILD_TIMEOUT + 600


def _insert_terraform(stack):
    """The Terraform order; a rerun of the stack finds the same state."""
    tf = TFConstructor(stack=stack,
                       execgroup_name=stack.tf_execgroup.name,
                       provider="aws",
                       resource_name=stack.parameter_name,
                       resource_type="cloud_parameters")

    tf.include(values={"aws_default_region": stack.aws_default_region})

    stack.tf_executor.insert(display=True, **tf.get())


def _insert_codebuild(stack):
    """The CodeBuild order.

    Its STATEFUL_ID is the engine's execution id, so it is the build's own, never the
    Terraform order's, and a rerun, which has a new run id, starts a new build.
    """
    build_name = f"run-cancel-build-{stack.run_id}"
    stateful_id = hashlib.md5(build_name.encode()).hexdigest()[:16]
    share_dir = "/var/tmp/share"
    run_share_dir = os.path.join(share_dir, stateful_id)

    build_envs = {
        "METHOD": "create",
        "STATEFUL_ID": stateful_id,
        "TMP_BUCKET": stack.tmp_bucket,
        "SHARE_DIR": share_dir,
        "WORKING_SUBDIR": "var/tmp/build",
        "RUN_SHARE_DIR": run_share_dir,
        "CHROOTFILES_DEST_DIR": run_share_dir,
        "WORKING_DIR": run_share_dir,
        "SCRIPT_NAME": "slow-build.sh",
        "BUILD_TIMEOUT": BUILD_TIMEOUT,
        "AWS_DEFAULT_REGION": stack.aws_default_region,
    }

    env_vars = {
        "CODEBUILD_PARAMS_HASH": stack.serialize({
            "env_vars": build_envs,
            "build_env_vars": build_envs}, json=False),
        "CHROOTFILES_DEST_DIR": run_share_dir,
        "AWS_DEFAULT_REGION": stack.aws_default_region,
        "WORKING_DIR": run_share_dir,
        "APP_NAME": "build",
        "APP_DIR": "var/tmp/build",
    }

    stack.build_execgroup.insert(display=True,
                                 name=build_name,
                                 env_vars=json.dumps(env_vars),
                                 timeout=BUILD_ORDER_TIMEOUT,
                                 human_description="CodeBuild: a build that sleeps 8 minutes")


def run(stackargs):

    stack = newStack(stackargs)
    stack.archive.run_timeout = 7200

    # The server.
    stack.parse.add_required(key="subnet_id", types="str")
    stack.parse.add_optional(key="public_subnet", default=False, types="bool")
    stack.parse.add_required(key="aws_default_region", tags="tfvar,db,resource,tf_exec_env", types="str")

    # The SSM parameter of the Terraform order.
    stack.parse.add_required(key="parameter_name", tags="tfvar,db", types="str")

    # The AI work, as agent_attempts takes it.
    stack.parse.add_required(key="task_name", types="str")
    stack.parse.add_required(key="task", types="str")
    stack.parse.add_required(key="result_selector", types="str")
    stack.parse.add_optional(key="max_attempts", default=2, types="int")
    stack.parse.add_required(key="task_schema", types="str")
    stack.parse.add_required(key="adapter", types="str")
    stack.parse.add_required(key="model", types="str")
    stack.parse.add_required(key="key_set_name", types="str")
    stack.parse.add_required(key="repository_url", types="str")
    stack.parse.add_optional(key="branch", default="", types="str")
    stack.parse.add_required(key="repository_credential_set_name", types="str")
    stack.parse.add_required(key="max_turns", types="int")
    stack.parse.add_required(key="max_budget_usd", types="float")
    stack.parse.add_required(key="artifact_prefix", types="str")
    stack.parse.add_optional(key="phase2complete_timeout", default=900, types="int")

    stack.add_execgroup("williaumwu:::config0_yamls_repos::run_cancel_check", "tf_execgroup")
    stack.add_execgroup("williaumwu:::config0_yamls_repos::run_cancel_check_build", "build_execgroup")

    stack.add_substack("config0-hub:::aws::agent_server")
    stack.add_substack("williaumwu:::config0_yamls_repos::day2_programs")
    stack.add_substack("config0-hub:::aws::agent_attempts")
    stack.add_substack("config0-hub:::config0_core::tf_executor")
    stack.add_substack("config0-hub:::config0_core::empty_stack")
    stack.add_substack("config0-hub:::config0_core::delete_resource")

    stack.init_variables()
    stack.init_execgroups()
    stack.init_substacks()

    hostname = f"ai-{stack.run_id.replace('_', '-')}"

    stack.agent_server.insert(display=True,
                              arguments={"jobs": ["server"],
                                         "hostname": hostname,
                                         "subnet_id": stack.subnet_id,
                                         "public_subnet": stack.public_subnet,
                                         "aws_default_region": stack.aws_default_region,
                                         "artifact_prefix": stack.artifact_prefix,
                                         "key_set_names": f"{stack.key_set_name},{stack.repository_credential_set_name}",
                                         "lifetime": "per_run"},
                              human_description=f"Create the per-run agent server {hostname}")
    stack.wait_all()
    stack.day2_programs.insert(display=True, arguments={})
    stack.wait_all()

    stack.set_parallel()
    _insert_terraform(stack)
    _insert_codebuild(stack)
    stack.agent_attempts.insert(display=True,
                                arguments={**{key: stack.get_attr(key) for key in ATTEMPTS_ARGUMENTS},
                                           "hostname": hostname},
                                human_description=f'Attempts of "{stack.task_name}" on {hostname}')
    # Closes the parallel block with the wait row over all three.
    stack.unset_parallel()

    for number in (1, 2):
        stack.empty_stack.insert(display=True,
                                 arguments={"description": f"queued order {number}: it starts only when the run is not cancelled"},
                                 human_description=f"Queued order {number}")

    stack.delete_resource.insert(display=True,
                                 arguments={"resource_type": "server",
                                            "hostname": hostname,
                                            "must_exists": "true"},
                                 human_description=f"Remove the per-run agent server {hostname}")

    return stack.get_results()
