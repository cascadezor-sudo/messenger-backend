async def handle_echo(data: dict, user_id: str) -> str:
    payload = data.get("payload")
    return f"Echo: {payload}"
