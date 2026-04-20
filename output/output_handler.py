import json
import os
import datetime


def save_signals(signals, output_file="output/signals.json"):
    os.makedirs("output", exist_ok=True)

    def serialize(obj):
        if isinstance(obj, (str, int, float, bool, type(None))):
            return obj

        if isinstance(obj, (datetime.datetime, datetime.date)):
            return obj.isoformat()

        if isinstance(obj, dict):
            return {k: serialize(v) for k, v in obj.items()}

        if isinstance(obj, list):
            return [serialize(i) for i in obj]

        if hasattr(obj, "__dict__"):
            return {k: serialize(v) for k, v in obj.__dict__.items()}

        return str(obj)

    serializable_signals = [serialize(s) for s in signals]

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(serializable_signals, f, indent=2, ensure_ascii=False)

    print(f"✅ Saved {len(signals)} signals to {output_file}")

    return {
        "json": output_file,
        "sqlite": None
    }