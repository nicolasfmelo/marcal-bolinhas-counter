"""
marcal-bolinhas-counter
Counts password dots (●) in password field screenshots using OpenCV.
"""

import sys
import argparse
from pathlib import Path

import cv2
import numpy as np


def find_password_fields(gray: np.ndarray) -> list[tuple[int, int, int, int]]:
    """
    Detect input field outlines via Canny edges.
    Returns list of (x, y, w, h) sorted top-to-bottom.
    """
    edges = cv2.Canny(gray, 30, 100)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    img_h, img_w = gray.shape
    fields = []
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        aspect = w / h if h > 0 else 0
        # Wide, moderately tall rectangles that span most of the image width
        if aspect > 4 and w > img_w * 0.5 and 40 < h < 200:
            fields.append((x, y, w, h))

    return sorted(fields, key=lambda r: r[1])


def count_dots_in_region(
    gray: np.ndarray,
    region: tuple[int, int, int, int],
    debug_img: np.ndarray | None = None,
    label: str = "",
) -> int:
    """
    Count password dots inside a field region using contour detection.
    Dots are small (~8-10px), near-circular, dark blobs on a white background.
    """
    x, y, w, h = region
    roi = gray[y : y + h, x : x + w]

    _, dark_mask = cv2.threshold(roi, 100, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(dark_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    dots = []
    for cnt in contours:
        bx, by, bw, bh = cv2.boundingRect(cnt)
        area = cv2.contourArea(cnt)
        aspect = bw / bh if bh > 0 else 0
        if 20 < area < 500 and 0.4 < aspect < 2.5:
            dots.append((bx, by, bw, bh))

    if debug_img is not None:
        cv2.rectangle(debug_img, (x, y), (x + w, y + h), (255, 0, 0), 2)
        for bx, by, bw, bh in dots:
            cx, cy = x + bx + bw // 2, y + by + bh // 2
            cv2.circle(debug_img, (cx, cy), max(6, bw), (0, 255, 0), 2)
        cv2.putText(
            debug_img,
            f"{label}: {len(dots)} dots",
            (x, y - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 0, 0),
            2,
        )

    return len(dots)


def count_password_dots(
    image_path: str | Path,
    output_path: str | Path | None = None,
) -> dict[str, int]:
    """
    Load a screenshot, detect password input fields, count the dots in each.

    Args:
        image_path: Path to the screenshot.
        output_path: Optional path to save an annotated debug image.

    Returns:
        Dict mapping "field_1", "field_2", … → dot count.
    """
    image_path = Path(image_path)
    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    img_bgr = cv2.imread(str(image_path))
    if img_bgr is None:
        raise ValueError(f"Could not read image: {image_path}")

    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    debug_img = img_bgr.copy() if output_path else None

    fields = find_password_fields(gray)

    # Filter: real password fields are very white (mean > 247) with low std
    password_fields = []
    for field in fields:
        x, y, w, h = field
        roi = gray[y : y + h, x : x + w]
        if roi.mean() > 247 and roi.std() < 30:
            password_fields.append(field)

    if not password_fields:
        print("No password fields detected. Try a cleaner screenshot.")
        return {}

    results: dict[str, int] = {}
    for i, field in enumerate(password_fields, start=1):
        label = f"field_{i}"
        results[label] = count_dots_in_region(gray, field, debug_img, label)

    if output_path and debug_img is not None:
        cv2.imwrite(str(output_path), debug_img)
        print(f"Debug image saved to: {output_path}")

    return results


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Count password dots (●) in a password field screenshot."
    )
    parser.add_argument("image", help="Path to the screenshot image")
    parser.add_argument("--output", "-o", default=None, help="Save annotated debug image")
    args = parser.parse_args()

    results = count_password_dots(args.image, args.output)
    if not results:
        sys.exit(1)

    print(f"\nFound {len(results)} password field(s):\n")
    total = 0
    for label, count in results.items():
        print(f"  {label}: {count} dot(s)")
        total += count
    print(f"\n  Total dots: {total}\n")


if __name__ == "__main__":
    main()
