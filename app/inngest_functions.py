import inngest

inngest = inngest.Inngest(app_id="report-api")


@inngest.create_function(
    fn_id="say-hello",
    trigger=inngest.TriggerEvent(event="test/hello"),
)
async def say_hello(ctx: inngest.Context):
    await ctx.step.sleep("wait-5-seconds", 5)
    return "Hello from the background!"