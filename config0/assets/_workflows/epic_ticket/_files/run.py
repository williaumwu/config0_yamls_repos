"""Work one ticket of an epic with no model: read it, ask a person, open its prepared branch as a draft, link it."""

import json


def run(workflowargs):
    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 3600
    workflow.parse.add_required(key="ticket_ref", types="str")
    workflow.parse.add_optional(key="parent_ticket", types="str", default="")
    workflow.parse.add_optional(key="parent_run_id", types="str", default="")
    workflow.parse.add_required(key="linear_set_name", types="str")
    workflow.parse.add_required(key="answer_wait_seconds", types="int")
    workflow.parse.add_required(key="repository_url", types="str")
    workflow.parse.add_required(key="repository_credential_set_name", types="str")
    workflow.parse.add_required(key="base_branch", types="str")
    workflow.parse.add_required(key="draft_branch_prefix", types="str")
    workflow.parse.add_required(key="draft_head", types="str")
    workflow.add_subworkflow("config0-hub:::aws::ticket_in")
    workflow.add_subworkflow("config0-hub:::aws::ticket_out")
    workflow.add_script("config0-hub:::aws::ai-workflow-connection", "connection")
    workflow.init_variables()
    workflow.init_subworkflows()
    workflow.init_scripts()

    task = workflow.ticket_ref.lower()
    ticket = {"task_name": task, "linear_set_name": workflow.linear_set_name}
    workflow.ticket_in.insert(display=True, arguments={**ticket, "ticket_ref": workflow.ticket_ref,
                                                    "parent_ticket": workflow.parent_ticket,
                                                    "parent_run_id": workflow.parent_run_id})
    workflow.add_interactive_order(message=f"Approve to open the draft for {workflow.ticket_ref}. Deny to fail this run.",
                                   timeout=workflow.answer_wait_seconds)
    # The branch is prepared before the run, so the story needs no model call.
    workflow.connection.run(display=True, timeout=300, human_description=f"Open the draft for {workflow.ticket_ref}",
                            env_vars={"AI_CONNECTION": "draft_pr", "AI_SET_NAME": workflow.repository_credential_set_name,
                                   "AI_REPOSITORY": workflow.repository_url, "AI_BASE": workflow.base_branch,
                                   "AI_BRANCH": f"{workflow.draft_branch_prefix}{task}", "AI_HEAD": workflow.draft_head,
                                   "AI_GROUP": workflow.run_id, "AI_TASK": task, "AI_TITLE": task,
                                   "AI_CHECKS": json.dumps({})})
    workflow.ticket_out.insert(display=True, arguments=ticket)
    return workflow.get_results()
