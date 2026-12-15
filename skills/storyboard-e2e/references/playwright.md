# Playwright setup

Use the repo's Playwright configuration, package manager, fixtures, and setup command. This helper supports browser pointer clicks on top-level DOM locators. Use the repo's own evidence for keyboard, drag, iframe, or native interactions.

1. Copy [capture.ts](../scripts/capture.ts) beside the tests or into their existing support directory. Use a synthetic profile and a fixed viewport where layout matters.
2. Mark the existing test with `@storyboard` and call the helper once. The same test still runs with screenshots disabled during ordinary Playwright execution.

```ts
import { expect, test } from "@playwright/test";
import { storyboard } from "./capture";

test("keep an activity after opening removal", { tag: "@storyboard" }, async ({ page }) => {
  await page.goto("/today");
  const row = page.getByText("Walk", { exact: true });
  const dialog = page.getByRole("dialog", { name: "Remove activity" });
  await storyboard(page, "Keep an activity", async (click) => {
    await click(page.getByRole("button", { name: "Remove Walk" }),
      "Click the minus on Walk", "The app asks for confirmation", dialog);
    await click(dialog.getByRole("button", { name: "Keep" }),
      "Keep the activity", "Walk stays on the plan", row, async () => {
        await expect(dialog).toBeHidden();
      });
  });
  await page.reload();
  await expect(row).toBeVisible();
});
```

3. From the target project root run:

```sh
node <storyboard-e2e-dir>/scripts/run.mjs path/to/journey.spec.ts
```

The runner resolves the project's installed `@playwright/test`, runs the specified spec filtered to `@storyboard`, and saves original frames plus a manifest under `artifacts/storyboards`. It renders the PNG with the installed sibling `storyboard` skill. Use `--renderer /path/to/render.py` for another install location and set `STORYBOARD_PYTHON` to the Python executable with Pillow if needed.

To run just capture with a repo-specific command, set `STORYBOARD_CAPTURE=1` and keep Playwright's output directory. To rerender without running a test, pass a saved manifest to `storyboard/scripts/render.py`. The capture helper saves CSS-scale screenshots and checks that the measured pointer lands on the captured target. When the check fails, make the initial layout stable before the action. If a verified frame clips its context, adjust the crop or choose a more specific visible result locator.
