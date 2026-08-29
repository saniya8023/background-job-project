import asyncio
import inngest

from app.main import reports


inngest = inngest.Inngest(app_id="report-api")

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