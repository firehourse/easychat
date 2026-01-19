import asyncio
import json
from collections import defaultdict
import websockets


# server 依 room 做轉發
rooms = defaultdict(set)


async def handler(ws):
    """websocket 監聽器"""
    room = None

    try:
        async for raw in ws:
            msg = json.loads(raw)
            # 擴充room
            if msg["type"] == "join":
                room = msg["room"]
                rooms[room].add(ws)
                continue

            if msg["type"] == "message":
                for peer in rooms[room]:
                    if peer is not ws:
                        await peer.send(json.dumps({
                            "from": msg["user"],
                            "message": msg["message"],
                        }))

    finally:
        if room is not None:
            rooms[room].discard(ws)


async def main():
    # 持續運行
    async with websockets.serve(handler, "0.0.0.0", 9003):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
