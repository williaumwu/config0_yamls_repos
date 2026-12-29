"""Test workflow for CON-131 phase 4 acceptance, step 5: an AI workflow whose
run_timeout is the number written below when config0.yaml sets none. It runs one
empty_stack order and nothing else (no server, no model call). The acceptance reads
the frozen run_timeout on the hub row and the QHost run row, then changes this
number, rescans, reruns, and checks the frozen value did not change.
"""


def run(workflowargs):

    workflow = newWorkflow(workflowargs)
    workflow.archive.run_timeout = 10800

    workflow.parse.add_optional(key="label", default="clock probe", types="str")

    workflow.add_subworkflow("config0-hub:::config0_core::empty_stack")

    workflow.init_variables()
    workflow.init_subworkflows()

    workflow.empty_stack.insert(display=True,
                                arguments={"description": workflow.label},
                                human_description=workflow.label)

    return workflow.get_results()