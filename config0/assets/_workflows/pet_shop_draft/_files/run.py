"""Plan a pet shop app in one conversation on a registered agent server.

The user names the server and says what they want. This file owns the rest: the
model, the limits, how the agent talks and the shape of the draft. To make your
own conversation, copy this file and change the values below.
"""

import json

INSTRUCTIONS = (
    "Ask one open-ended question at a time in plain text, without ask_user or menus. "
    "Keep replies short unless I request details. Wait for my next message after each reply. "
    "Use only the latest requirements. Do not write code or apply changes."
)

# How each chat runtime's agent hands over the draft.
HAND_OVER = {
    "ovis": "Return the structured draft only after I explicitly request it.",
    "t3": "Use t3_submit_output only after I explicitly request it.",
}

# The draft the conversation must end with. It is a plan, so apply is always false.
DRAFT = {
    "type": "object",
    "additionalProperties": False,
    "required": ["shop", "database", "plan", "apply"],
    "properties": {
        "shop": {"type": "string", "minLength": 1},
        "database": {"type": "string", "minLength": 1},
        "plan": {"type": "string", "minLength": 1},
        "apply": {"type": "boolean", "const": False},
    },
}


def run(wf):
    # Covers the hour of conversation below, the hand over and the result.
    wf.run_timeout = 7200

    hostname = wf.required("hostname", types="str")
    task = wf.required("task", types="str")
    # The server's chat runtime. Leave it out unless the server runs T3.
    adapter = wf.required("adapter", default="ovis", choices=["ovis", "t3"], types="str")

    wf.add_subworkflow("config0-hub:::aws::agent_submit")

    # The server row lists the S3 prefixes the server may use: the tenant's own,
    # and Config0's prefix for done markers. The conversation goes under the tenant's.
    server = wf.get_resource(resource_type="server", hostname=hostname,
                             must_be_one=True, overlay_tfstate=False)[0]
    done_prefix = f"s3://{wf.tmp_bucket}/executions/agent/{hostname}/"
    grants = [prefix for prefix in server.get("artifact_prefixes") or [] if prefix != done_prefix]
    if len(grants) != 1:
        raise ValueError(f"server {hostname} needs one artifact_prefix of its own, found {grants}")

    wf.workflows.agent_submit.insert(display=True, arguments={
        "call_name": "thread-c",
        "hostname": hostname,
        "artifact_prefix": f"{grants[0].rstrip('/')}/c/",
        "adapter": adapter,
        "dialogue": True,
        "model": "openai/gpt-6.3-astra",
        "key_set_name": "OPENAI_API_KEY",
        "repository_url": "https://github.com/config0-hub/aws_storage",
        "branch": "main",
        "max_turns": 40,
        "max_budget_usd": 5,
        "phase2complete_timeout": 3600,
        "task": f"{task} {INSTRUCTIONS} {HAND_OVER[adapter]}",
        "task_schema": json.dumps(DRAFT),
    }, human_description="Plan a pet shop app with the user")
