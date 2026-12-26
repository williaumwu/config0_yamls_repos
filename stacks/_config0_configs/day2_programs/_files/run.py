"""Install the two test programs only on this run's disposable server."""


def run(stackargs):
    stack = newStack(stackargs)
    stack.add_script("williaumwu:::config0_yamls_repos::day2-programs", "installer")
    stack.init_variables()
    stack.init_scripts()
    hostname = f"ai-{stack.run_id.replace('_', '-')}"
    server = stack.get_resource(resource_type="server", hostname=hostname,
                                must_be_one=True, overlay_tfstate=False)[0]
    if server.get("addon_id") or server["account_id"] != "570017720022" or server["region"] != "ap-northeast-1":
        raise ValueError("Expected the day-two per-run server in Tokyo")
    # A script run is single-phase: the inserter refuses a timeout above 600.
    stack.installer.run(
        env_vars={"AI_INSTANCE": server["instance_id"], "AI_HOSTNAME": hostname},
        timeout=600, display=True, human_description=f"Install day-two programs on {hostname}",
    )
    return stack.get_results()
