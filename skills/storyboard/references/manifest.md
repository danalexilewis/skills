# Rendering storyboards

Python 3.10+ and Pillow 10.1+ are required. If Pillow is missing, use a disposable virtual environment and install it there with `python -m pip install Pillow`.

## Manifest

Save a JSON file beside the source PNGs or JPEGs. Frame paths are relative to the manifest. Dimensions and annotation coordinates use original image pixels with the origin at the top left.

```json
{
  "version": 1,
  "title": "Send a draft for review",
  "columns": 2,
  "steps": [
    {
      "caption": "Open the draft",
      "frame": {"file": "draft.png"}
    },
    {
      "action": "Select Request review",
      "consequence": "The draft appears in the review queue",
      "before": {"file": "request.png", "box": {"x": 72, "y": 84, "width": 120, "height": 40}},
      "point": {"x": 101, "y": 104},
      "after": {"file": "queue.png", "box": {"x": 30, "y": 122, "width": 310, "height": 48}}
    }
  ]
}
```

- Use a caption and frame for a single image. Use action, consequence, before, and after when pairing images. Both kinds can appear in one sheet.
- Boxes and points are optional. Use a point only for a known interaction coordinate. For a schematic or manually reconstructed sequence, describe it as such in the title or captions.
- An optional `crop` with the same fields as `box` controls the visible region. Keep the annotation inside it. Without a crop the renderer fits the full frame, including wide or tall layouts.
- `columns` accepts 1–3. Default is one column for up to three steps, two for longer sheets. When labels or UI are too small, crop around the relevant context, use fewer columns, or split the sequence.
- The paired format accepts manifests produced by the companion Playwright capture helper and by the original Yatma storyboard script. If a different tool records CSS pixels against device-scale screenshots, convert the coordinates to image pixels first.
