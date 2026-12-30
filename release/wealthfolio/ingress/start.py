"""Run upstream and Ingress gateway as one non-root, signal-aware service."""
import asyncio
import os
import signal
from aiohttp import web
from gateway import create_app

async def main():
    app = create_app(os.environ["WF_CORS_ALLOW_ORIGINS"].split(","))
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    server = None
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for signum in (signal.SIGTERM, signal.SIGINT):
        loop.add_signal_handler(signum, stop.set)
    try:
        # Keep server credentials in child environment; never put them in argv/logs.
        server = await asyncio.create_subprocess_exec("/usr/local/bin/wealthfolio-server")
        await web.TCPSite(runner, "0.0.0.0", 8099).start()
        waiter = asyncio.create_task(server.wait())
        requested = asyncio.create_task(stop.wait())
        done, pending = await asyncio.wait({waiter, requested}, return_when=asyncio.FIRST_COMPLETED)
        for task in pending:
            task.cancel()
        if waiter in done:
            return waiter.result() or 1
        return 0
    finally:
        if server and server.returncode is None:
            server.terminate()
            try:
                await asyncio.wait_for(server.wait(), 30)
            except asyncio.TimeoutError:
                server.kill()
                await server.wait()
        await runner.cleanup()

if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
