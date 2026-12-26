"""Run one Ansible playbook on the Docker host through its regional SSM executor."""

import json


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="hostname", types="str")
    stack.parse.add_required(key="install_name", types="str")
    stack.add_execgroup("williaumwu:::config0_yamls_repos::day1_docker_check", "docker_check")
    stack.init_variables()
    stack.init_execgroups()

    stack.add_groups_to_host(
        display=True,
        human_description="Check Docker on the SSM host with Ansible",
        env_vars=json.dumps({"METHOD": "create", "ANS_VAR_exec_ymls": "check-docker.yml"}),
        workspace_id=stack.random_id(size=10),
        automation_phase="validation",
        hostname=stack.hostname,
        install_name=stack.install_name,
        groups=[stack.docker_check.name],
    )
    return stack.get_results()
