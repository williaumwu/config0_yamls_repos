"""Run-mode acceptance fixture. No AWS resources, only shell orders and QHost rows."""

from typing import Any


class Main(newSchedWorkflow):
    def __init__(self, workflowargs: dict[str, Any]) -> None:
        newSchedWorkflow.__init__(self, workflowargs)
        self.parse.add_required(key="output_name", types="str")
        self.parse.add_optional(key="fail", default=False, types="bool")
        self.parse.add_optional(key="dependency_name", default=None, types="str")

    def run_produce(self) -> None:
        workflow = self.workflow
        workflow.init_variables()
        value = {"producer_run_id": workflow.run_id}
        if workflow.dependency_name:
            value["upstream"] = workflow.get_run_output(workflow.dependency_name)
        workflow.record_vars_set(values={
            "name": workflow.output_name,
            "producer_run_id": workflow.run_id,
            "value": value,
        })
        workflow.add_external_cmd(
            cmd="exit 1" if workflow.fail else "echo produced",
            role="external/cli/execute",
        )

    def run_consume(self) -> None:
        workflow = self.workflow
        workflow.init_variables()
        rows = workflow.get_resource(
            name=workflow.output_name,
            resource_type="vars_set",
            ref_schedule_id=workflow.schedule_id,
            must_be_one=True,
        )
        workflow.record_run_output(value={
            "consumer_run_id": workflow.run_id,
            "producer_run_id": rows[0]["producer_run_id"],
            "value": rows[0]["value"],
        })
        workflow.add_external_cmd(cmd="echo consumed", role="external/cli/execute")

    def run_handle_failure(self) -> None:
        workflow = self.workflow
        workflow.init_variables()
        workflow.record_run_output(value={"failure_handled": True, "run_id": workflow.run_id})
        workflow.add_external_cmd(cmd="echo failure-handled", role="external/cli/execute")

    def run(self) -> Any:
        self.add_job("produce")
        self.add_job("consume")
        self.add_job("handle_failure")
        return self.finalize_jobs()

    def schedule(self) -> Any:
        sched = self.new_schedule()
        sched.job = "produce"
        sched.archive.run_timeout = 180
        sched.archive.timewait = 1
        sched.on_success = ["consume"]
        sched.on_failure = ["handle_failure"]
        self.add_schedule()

        sched = self.new_schedule()
        sched.job = "consume"
        sched.archive.run_timeout = 180
        sched.archive.timewait = 1
        self.add_schedule()

        sched = self.new_schedule()
        sched.job = "handle_failure"
        sched.archive.run_timeout = 180
        sched.archive.timewait = 1
        self.add_schedule()
        return self.get_schedules()
