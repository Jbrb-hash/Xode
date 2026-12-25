def test(args: dict[str, str]) -> str:
    naam = args.get("naam", "wereld")
    return f"Hallo, {naam}!"
