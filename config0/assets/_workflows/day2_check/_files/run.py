"""Bind the fixed check to the planted SHA or the work result in this run."""


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.parse.add_required(key="stage", types="str", choices=["plant", "repair"])
    workflow.parse.add_required(key="branch", types="str")
    workflow.parse.add_required(key="plant_commit", types="str")
    workflow.add_script("williaumwu:::config0_yamls_repos::day2-check", "checker")
    workflow.init_variables()
    workflow.init_scripts()
    hostname = f"ai-{workflow.run_id.replace('_', '-')}"
    server = workflow.get_resource(resource_type="server", hostname=hostname,
                                   must_be_one=True, overlay_tfstate=False)[0]
    if server.get("addon_id") or server["account_id"] != "570017720022" or server["region"] != "ap-northeast-1":
        raise ValueError("Expected the day-two per-run server in Tokyo")
    branch, head = workflow.branch, workflow.plant_commit
    if workflow.stage == "repair":
        group = workflow.get_resource(resource_type="attempt_group", match={"name": "repair", "run_id": workflow.run_id},
                                      must_be_one=True, overlay_tfstate=False)[0]
        work, = group["attempts"]
        diff = work["work"]["diff_range"]
        if group["outcome"] != "succeeded" or diff["commit"] != workflow.plant_commit:
            raise ValueError("Expected one successful repair from the planted commit")
        branch, head = group["attempt_branch"], diff["head"]
    workflow.checker.run(
        env_vars={
            "AI_INSTANCE": server["instance_id"], "AI_STAGE": workflow.stage, "AI_BRANCH": branch,
            "AI_HEAD": head, "AI_PLANT": workflow.plant_commit,
        },
        timeout=600, display=True, human_description=f"Check the {workflow.stage} commit on {hostname}",
    )
    return workflow.get_results()
