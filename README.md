# PortalCamera-Filters · V1.6
Create **public** repository `juy312/PortalCamera-Filters`, branch `main`, and upload the contents of this directory (not the directory itself). Do not upload the Android source ZIP or signing key. Enable GitHub Actions, workflow write permissions if required, and run Update filter catalog after uploading assets. The app fetches raw catalog.json, not GitHub Pages. Catalog refresh occurs on launch/resume (if five minutes elapsed), every five minutes while active, or via Filters > Refresh GitHub.
 
| Folder | File | Category |
| --- | --- | --- |
| frames/ | transparent PNG | Frames |
| places/ | JPG/JPEG or PNG | Places (person segmentation) |
| face-2d/eyes/ | transparent PNG centered over eyes | Faces |
| face-2d/forehead/ | transparent PNG centered on forehead | Faces |
| face-2d/nose/ | transparent PNG centered on nose | Faces |
| face-2d/mouth/ | transparent PNG centered on mouth | Faces |
 
Use lowercase extensions, ASCII filenames, 8 MiB max, 4096px max dimensions. 1920×1080 for landscape full-screen images; 1080×1920 for portrait design. The renderer crops to cover; keep decorations inside safe margins. For faces use a transparent canvas around the artwork, centered. The engine applies each sticker to the detected face list. Tested on builds only, not on Portal hardware. The app caches catalog and previously downloaded images, subject to 64 MiB cache limit; a new image needs connectivity at least once. Frames, Places and Faces 2D are the supported data formats. 3D/animated/LUT are reserved interfaces only; native built-in animated/3D effects remain available. No separate Jeeliz interface.

## Pig filters
Pig Nose and Pig Ears attach to separate landmarks. Pig Face is an optional combined PNG with fixed spacing; check alignment on the device.
