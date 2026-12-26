"""Work one ticket of an epic with no model: read it, ask a person, open its prepared branch as a draft, link it."""

import json


def run(stackargs):
    stack = newStack(stackargs)
    stack.archive.run_timeout = 3600
    stack.parse.add_required(key="ticket_ref", types="str")
    stack.parse.add_optional(key="parent_ticket", types="str", default="")
    stack.parse.add_optional(key="parent_run_id", types="str", default="")
    stack.parse.add_required(key="linear_set_name", types="str")
    stack.parse.add_required(key="answer_wait_seconds", types="int")
    stack.parse.add_required(key="repository_url", types="str")
    stack.parse.add_required(key="repository_credential_set_name", types="str")
    stack.parse.add_required(key="base_branch", types="str")
    stack.parse.add_required(key="draft_branch_prefix", types="str")
    stack.parse.add_required(key="draft_head", types="str")
    stack.add_substack("config0-hub:::aws::ticket_in")
    stack.add_substack("config0-hub:::aws::ticket_out")
    stack.add_script("config0-hub:::aws::ai-workflow-connection", "connection")
    stack.init_variables()
    stack.init_substacks()
    stack.init_scripts()

    task = stack.ticket_ref.lower()
    ticket = {"task_name": task, "linear_set_name": stack.linear_set_name}
    stack.ticket_in.insert(display=True, arguments={**ticket, "ticket_ref": stack.ticket_ref,
                                                    "parent_ticket": stack.parent_ticket,
                                                    "parent_run_id": stack.parent_run_id})
    stack.add_interactive_order(message=f"Approve to open the draft for {stack.ticket_ref}. Deny to fail this run.",
                                timeout=stack.answer_wait_seconds)
    # The branch is prepared before the run, so the story needs no model call.
    stack.connection.run(display=True, timeout=300, human_description=f"Open the draft for {stack.ticket_ref}",
                         env_vars={"AI_CONNECTION": "draft_pr", "AI_SET_NAME": stack.repository_credential_set_name,
                                   "AI_REPOSITORY": stack.repository_url, "AI_BASE": stack.base_branch,
                                   "AI_BRANCH": f"{stack.draft_branch_prefix}{task}", "AI_HEAD": stack.draft_head,
                                   "AI_GROUP": stack.run_id, "AI_TASK": task, "AI_TITLE": task,
                                   "AI_CHECKS": json.dumps({})})
    stack.ticket_out.insert(display=True, arguments=ticket)
    return stack.get_results()
