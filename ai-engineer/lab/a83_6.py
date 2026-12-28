# Purpose: the same claim as real Temporal code (pip install temporalio). Not run here, because a Temporal server is needed for it: "temporal server start-dev" starts one on your computer. The path is ordinary Python; everything that acts is an activity.
import asyncio
from datetime import timedelta
from temporalio import activity, workflow
from temporalio.client import Client
from temporalio.common import RetryPolicy
from temporalio.worker import Worker
@activity.defn
async def read_claim(claim: int) -> dict: return {"claim": claim, "amount": 60_000}            # databases, model calls, mails: all of that is allowed only in activities
@activity.defn
async def pay(claim: int, amount: int, key: str) -> str: return f"{amount} paid"               # the key goes on to the bank: Temporal repeats activities, too
@activity.defn
async def ask_customer(claim: int) -> str: return "mail sent"
@workflow.defn
class Refund:
    def __init__(self): self.approved_by = None
    @workflow.signal
    def approve(self, person: str): self.approved_by = person                                # comes from outside: a button in your app
    @workflow.run
    async def run(self, claim: int) -> str:
        opt = dict(start_to_close_timeout=timedelta(minutes=2), retry_policy=RetryPolicy(maximum_attempts=5, backoff_coefficient=2))
        c = await workflow.execute_activity(read_claim, claim, **opt)
        if c["amount"] > 50_000: await workflow.wait_condition(lambda: self.approved_by is not None, timeout=timedelta(days=7))
        await workflow.execute_activity(pay, args=[claim, c["amount"], f"{workflow.info().workflow_id}-pay"], **opt)
        await asyncio.sleep(14 * 24 * 3600)                                                  # nothing runs for 14 days; the server remembers when to go on
        return await workflow.execute_activity(ask_customer, claim, **opt)
async def main():
    client = await Client.connect("localhost:7233")
    async with Worker(client, task_queue="claims", workflows=[Refund], activities=[read_claim, pay, ask_customer]):
        h = await client.start_workflow(Refund.run, 4711, id="claim-4711", task_queue="claims"); await h.signal(Refund.approve, "Meena"); print(await h.result())
if __name__ == "__main__": asyncio.run(main())
