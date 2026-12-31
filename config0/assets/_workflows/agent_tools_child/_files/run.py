"""Save a new ticket number, then keep busy for the minutes the author asks for. Creates nothing in AWS."""


def run(wf):
    minutes = wf.optional("minutes", default=0, types="int")

    # Made while this run works, so a caller learns it only by reading what the run saved.
    wf.run_store.set("ticket", wf.random_id())

    for minute in range(1, minutes + 1):
        wf.add_external_cmd(cmd="sleep 60", timeout=120, display=True,
                            human_description=f"Work for minute {minute} of {minutes}")
    wf.add_external_cmd(cmd="echo done", display=True, human_description="Finish the ticket")
