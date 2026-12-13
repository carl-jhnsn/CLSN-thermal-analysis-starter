import argparse
import re
from collections import Counter
from pathlib import Path


def parse_idf_objects(idf_path: Path):
    """Parse top-level IDF objects and their field lists."""
    text = idf_path.read_text(encoding="utf-8", errors="ignore")
    cleaned_lines = []
    for line in text.splitlines():
        no_comment = line.split("!", 1)[0].strip()
        if no_comment:
            cleaned_lines.append(no_comment)

    joined = " ".join(cleaned_lines)
    raw_objects = [obj.strip() for obj in joined.split(";") if obj.strip()]

    parsed = []
    for raw in raw_objects:
        fields = [f.strip() for f in raw.split(",")]
        obj_type = fields[0]
        parsed.append((obj_type, fields[1:]))
    return parsed


def summarize_idf(idf_path: Path) -> None:
    objects = parse_idf_objects(idf_path)
    counts = Counter(obj_type for obj_type, _ in objects)

    print(f"=== IDF Summary: {idf_path} ===")
    print(f"Total objects: {len(objects)}
")
    print("Object counts:")
    for obj_type, cnt in sorted(counts.items()):
        print(f"  - {obj_type}: {cnt}")

    print("
Materials:")
    for obj_type, fields in objects:
        if obj_type == "Material" and len(fields) >= 6:
            print(
                f"  - {fields[0]}: thickness={fields[2]} m, "
                f"k={fields[3]} W/(m*K), density={fields[4]} kg/m3, cp={fields[5]} J/(kg*K)"
            )

    print("
Constructions:")
    for obj_type, fields in objects:
        if obj_type == "Construction" and len(fields) >= 2:
            print(f"  - {fields[0]} -> {' | '.join(fields[1:])}")

    print("
Building Surfaces:")
    for obj_type, fields in objects:
        if obj_type == "BuildingSurface:Detailed" and len(fields) >= 6:
            print(f"  - {fields[0]} ({fields[1]}): construction={fields[2]}, zone={fields[3]}, boundary={fields[5]}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect objects, materials, and surfaces in an EnergyPlus IDF file.")
    parser.add_argument("--idf", type=Path, default=Path("models/sample_single_zone.idf"), help="Path to .idf file")
    args = parser.parse_args()
    summarize_idf(args.idf)


if __name__ == "__main__":
    main()
