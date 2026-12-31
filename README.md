# Batch Image Compressor · PixelCrate

**Make every image fit the limit.** A single HTML file by [vbqu](https://github.com/vbqu).

Choose a ceiling in kilobytes and drop in a folder's worth of images. PixelCrate checks every encoded file against that ceiling. Save one result or download the whole batch as a ZIP.

[Download ZIP](https://github.com/vbqu/batch-image-compressor/archive/refs/heads/main.zip) · [View source](index.html)

![Three landscapes compressed below 35 kB each](preview.png)

## Quick start

1. Save [index.html](https://github.com/vbqu/batch-image-compressor/blob/main/index.html) using GitHub's **Download raw file** button. Open the saved file in a recent desktop Chromium browser.
2. Choose a target per image. For a 2 MB upload limit, enter 2000. One kB means 1,000 bytes.
3. Drop in still JPG, PNG or WebP files. Select **WebP** to keep transparency or **JPEG** to flatten onto white.
4. Click **Compress batch**. Check the dimensions before saving, especially for screenshots with small text. **Download ZIP** includes only successful outputs.

The app runs offline. It has no server, accounts, remote assets, analytics or runtime dependencies. The page blocks network connections through its content security policy. Original files stay untouched.

## How it works

The browser decodes one image at a time. PixelCrate tries quality 0.96, then tests 0.55 and searches between the two for a higher setting that fits. When the lower setting still exceeds the limit, it scales down and repeats. It checks the actual byte count before offering a download. If no attempt fits, the row shows an error.

ZIP entries have a numeric prefix so duplicate filenames stay distinct. The archive stores the encoded bytes directly. Its total size includes ZIP headers and the target applies to each image individually.

## Limits

- Up to 50 inputs and 200 MB per batch. Very large photos can run out of memory during decoding. Try smaller batches on mobile.
- The initial canvas is capped at 24 megapixels and 8,192 pixels per edge. Smaller output dimensions may be necessary. Images are never enlarged.
- This is a lossy still-image tool. Animation, camera metadata and color profiles may be lost. An already optimized input can grow while staying under the chosen ceiling.
- Browser encoders vary. JPEG is a fallback when a browser lacks WebP encoding.

## Tests

Use Python 3, Playwright and Pillow. No packages are needed for the app itself.

```sh
python -m pip install playwright pillow
python -m playwright install chromium
python test.py
```

Set CHROMIUM to override the browser executable. The tests generate sample landscapes, run the app offline, check ZIP integrity, byte ceilings, decoding, transparency, duplicate names, corrupt input and a 375-pixel viewport. They refresh preview.png in the working directory.

[MIT](LICENSE) · vbqu
