"""Bind the fixed check to the planted SHA or the work result in this run."""


def run(stackargs):
    stack = newStack(stackargs)
    stack.parse.add_required(key="stage", types="str", choices=["plant", "repair"])
    stack.parse.add_required(key="branch", types="str")
    stack.parse.add_required(key="plant_commit", types="str")
    stack.add_script("williaumwu:::config0_yamls_repos::day2-check", "checker")
    stack.init_variables()
    stack.init_scripts()
    hostname = f"ai-{stack.run_id.replace('_', '-')}"
    server = stack.get_resource(resource_type="server", hostname=hostname,
                                must_be_one=True, overlay_tfstate=False)[0]
    if server.get("addon_id") or server["account_id"] != "570017720022" or server["region"] != "ap-northeast-1":
        raise ValueError("Expected the day-two per-run server in Tokyo")
    branch, head = stack.branch, stack.plant_commit
    if stack.stage == "repair":
        group = stack.get_resource(resource_type="attempt_group", match={"name": "repair", "run_id": stack.run_id},
                                   must_be_one=True, overlay_tfstate=False)[0]
        work, = group["attempts"]
        diff = work["work"]["diff_range"]
        if group["outcome"] != "succeeded" or diff["commit"] != stack.plant_commit:
            raise ValueError("Expected one successful repair from the planted commit")
        branch, head = group["attempt_branch"], diff["head"]
    stack.checker.run(
        env_vars={
            "AI_INSTANCE": server["instance_id"], "AI_STAGE": stack.stage, "AI_BRANCH": branch,
            "AI_HEAD": head, "AI_PLANT": stack.plant_commit,
        },
        timeout=600, display=True, human_description=f"Check the {stack.stage} commit on {hostname}",
    )
    return stack.get_results()
