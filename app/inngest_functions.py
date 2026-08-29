import asyncio
import inngest

from app.main import reports


inngest = inngest.Inngest(app_id="report-api")


@inngest.create_function(
    fn_id="say-hello",
    trigger=inngest.TriggerEvent(event="test/hello"),
)
async def say_hello(ctx: inngest.Context):
    await ctx.step.sleep("wait-5-seconds", 5)
    return "Hello from the background!"

@inngest.create_function(
    fn_id="make-report",
    trigger=inngest.TriggerEvent(event="report/requested"),
    retries=2,
)
async def make_report(ctx: inngest.Context):
    event = ctx.event

    report_id = event.data["id"]
    topic = event.data["topic"]

    async def slow_work():
        await asyncio.sleep(8)
        return True

    await ctx.step.run(
        "do-the-slow-work",
        slow_work,
    )

    async def build_report():
        if topic == "fail":
            raise RuntimeError("The report oven is broken!")

        result = f"Report generated successfully for topic: {topic}"

        reports[report_id]["status"] = "done"
        reports[report_id]["result"] = result

        return result

    return await ctx.step.run(
        "build-report",
        build_report,
    )

@inngest.create_function(
    fn_id="heartbeat",
    trigger=inngest.TriggerCron(cron="* * * * *"),
)
async def heartbeat(ctx: inngest.Context):
    pending = sum(
        1 for report in reports.values()
        if report["status"] == "pending"
    )

    done = sum(
        1 for report in reports.values()
        if report["status"] == "done"
    )

    failed = sum(
        1 for report in reports.values()
        if report["status"] == "failed"
    )

    summary = (
        f"Heartbeat summary: "
        f"pending={pending}, "
        f"done={done}, "
        f"failed={failed}"
    )

    print(summary)

    return summary