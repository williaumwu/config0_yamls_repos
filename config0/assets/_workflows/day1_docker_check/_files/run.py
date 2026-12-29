"""Run one Ansible playbook on the Docker host through its regional SSM executor."""

import json


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="hostname", types="str")
    workflow.parse.add_required(key="install_name", types="str")
    workflow.add_execgroup("williaumwu:::config0_yamls_repos::day1_docker_check", "docker_check")
    workflow.init_variables()
    workflow.init_execgroups()

    workflow.add_groups_to_host(
        display=True,
        human_description="Check Docker on the SSM host with Ansible",
        env_vars=json.dumps({"METHOD": "create", "ANS_VAR_exec_ymls": "check-docker.yml"}),
        workspace_id=workflow.random_id(size=10),
        automation_phase="validation",
        hostname=workflow.hostname,
        install_name=workflow.install_name,
        groups=[workflow.docker_check.name],
    )
    return workflow.get_results()
