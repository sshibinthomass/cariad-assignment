"""Entry point: analyze all 4 coffee machine HMI images through the LangGraph pipeline."""

import json
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

from hmi_qa.graph import build_graph
from hmi_qa.models import encode_image
from hmi_qa.prompts import IMAGE_FILES, SYSTEM_PROMPT


def main():
    load_dotenv()

    graph = build_graph()
    results_dir = Path("results")
    results_dir.mkdir(exist_ok=True)

    # Single timestamp used in all filenames for this run (UTC, timezone-aware)
    run_ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    all_results = {}

    for image_id in sorted(IMAGE_FILES):
        filename = IMAGE_FILES[image_id]
        image_path = Path(filename)

        if not image_path.exists():
            print(f"[SKIP] Image {image_id} ({filename}) not found.")
            continue

        print(f"\n{'='*60}")
        print(f"Analyzing Image {image_id}: {filename}")
        print(f"{'='*60}")

        image_base64 = encode_image(str(image_path))

        state = {
            "image_path": str(image_path),
            "image_id": image_id,
            "image_base64": image_base64,
            "system_prompt": SYSTEM_PROMPT,
        }

        print("  Step 1: detect warnings / popup / screen type (OpenAI).")
        result = graph.invoke(state)
        final = result["final_result"]

        screen_type = final.get("openai_analysis", {}).get("screen_type")
        print(f"  Detected screen_type: {screen_type}")

        if screen_type == "warning_screen":
            print("  Warning screen detected -> stopping after warning extraction (no beverage items).")
        else:
            print("  Step 2: extract beverage items (menu screen).")

        # Attach timestamp (UTC ISO format) to each per-image result (UTC, timezone-aware)
        final["generated_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        all_results[image_id] = final

        output_file = results_dir / f"image_{image_id}_result_{run_ts}.json"
        output_file.write_text(json.dumps(final, indent=2, ensure_ascii=False))
        print(f"  Saved: {output_file}")

        # Small summary for this image (OpenAI)
        oa = final.get("openai_analysis") or {}
        print(
            "  Summary: "
            f"{len(oa.get('beverages', []))} beverages, "
            f"{len(oa.get('warnings', []))} warnings, "
            f"popup={'yes' if oa.get('popup') else 'no'}."
        )

    # Add a top-level timestamp for the summary file as well (UTC, timezone-aware)
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "results": all_results,
    }

    summary_file = results_dir / f"all_results_{run_ts}.json"
    summary_file.write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"\nAll results saved to {summary_file}")


if __name__ == "__main__":
    main()
