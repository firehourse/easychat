import asyncio
import json
import sys

import websockets


async def sender(ws, user):
    """持續接收使用者輸入"""
    loop = asyncio.get_event_loop()

    while True:
        # 丟給 executor，避免卡住 event loop
        msg = await loop.run_in_executor(None, sys.stdin.readline)

        await ws.send(json.dumps({
            "type": "message",
            "user": user,
            "message": msg.rstrip(),
        }))


async def receiver(ws):
    """持續接收 server 推送的訊息"""
    async for raw in ws:
        msg = json.loads(raw)
        print(f"[{msg['from']}] {msg['message']}")


async def main():
    user = sys.argv[1]
    room = sys.argv[2]

    async with websockets.connect("ws://localhost:9003") as ws:
        # 宣告 routing 目標
        await ws.send(json.dumps({
            "type": "join",
            "room": room,
        }))

        # 同時跑兩個coroutine
        await asyncio.gather(
            sender(ws, user),
            receiver(ws),
        )


if __name__ == "__main__":
    asyncio.run(main())
