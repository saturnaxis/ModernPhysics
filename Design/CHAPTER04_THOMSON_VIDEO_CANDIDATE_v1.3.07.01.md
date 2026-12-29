# Existing Thomson video presentation candidate — v1.3.07.01

Candidate only, based on v1.3.07. The existing first markdown cell (cell index 0) and every other notebook cell remain byte-for-byte unchanged. Replace only the raw centered iframe block at integration, if authorized; preserve the surrounding prose verbatim and no new figure number.

## Identity and media audit (2026-12-29)

- [Original YouTube watch page](https://www.youtube.com/watch?v=JUJPyQtoB5E): verified title “Thomson's Plum Pudding Model of the Atom,” publisher Veritasium (verified channel), duration 2:16; [creator channel](https://www.youtube.com/@veritasium). Educational catalog Ascend LX credits Dr. Derek Muller/Veritasium; Open Source Physics Singapore also identifies the same video.
- Scientific suitability: the publisher's summary explicitly identifies the electron and diffuse positive charge in the historical Thomson model; the educator description identifies the food analogy. This is directly relevant to §4.1, not a substitute for the analytical or historical exposition. No scientific correction or additional claim beyond the existing chapter. Full scene-by-scene review and audio quality remain unverified because playback stalled.
- Watch-page player showed play/pause and English-interface subtitles/closed captions controls, duration 136 seconds, but remained at 0:00 with media readyState 0, black buffering screen. Actual playback, audio language/quality, caption language and accuracy could not be verified. Direct embed URL displayed “Video player configuration error Error 153,” consistent with a direct navigation lacking an embedding referrer; it does not establish whether the video owner disables embedding. Verify on the hosted book HTTPS origin, which supplies an origin referrer. Do not claim either the external video is broken for all viewers or that embedded playback is verified. Author must confirm playback, caption quality and full scientific suitability before promotion. If it fails on the actual book, seek author approval for a link-only alternative or a different verified source; never silently replace the original.
- No downloads, rehosting, tracking changes or new dependencies. Preserve the original video ID; YouTube remains an external dependency with an explicit direct fallback and chapter text equivalent.

## Exact proposal

[MyST snippet](candidates/thomson-video-v1.3.07.01/watch.md), [standalone HTML preview](candidates/thomson-video-v1.3.07.01/Thomson-video-v1.3.07.01.html) and [registry](CHAPTER04_THOMSON_VIDEO_CANDIDATE.json). Native tip admonition patterned on existing Chapter 3 video conventions, explicitly labeled Watch; 720 × 405 intrinsic player, existing CSS responsive 16:9 rule, no autoplay request, fullscreen, accessible iframe title, lazy loading, origin-preserving referrer policy, short watching prompt also serving as a concept summary, credit and visible direct link. Standalone preview uses exact production video CSS and a lightweight approximation of book admonition theme; it is not a full rendered JupyterBook page. Local file URLs may trigger the same referrer error; the direct link remains useful. Candidate content resides outside instructional notebooks.

## Author review checklist

- [ ] Original clip identity, credit, duration and historical/physical suitability after reviewing actual playback.
- [ ] Focused prompt and native Watch presentation, original context preserved.
- [ ] Player geometry, mobile containment, light/dark appearance and readable caption/credit.
- [ ] Accessible player title, actual keyboard controls, captions or equivalent accessible content and working fallback.
- [ ] Successful embedded playback on an HTTPS origin with referrer; approve integration only after unresolved playback/caption questions are resolved.

Candidate source gate verifies exact fingerprint, unchanged original cell, source/preview parity, URL, dimensions, title, direct fallback, credit and no autoplay. New hosted standalone browser gate checks 12 layout/focus combinations (390/768/1280px, light/dark, 100/120% CSS zoom) using an intentionally inert network fixture; this measures outer geometry, never substitutes for real playback. Full native rendered-page browser verification is required at integration. No existing gate replaced. Candidate-era cell fingerprint/test must be archived at integration and active checks updated explicitly; all prior protections remain.

Next: v1.3.07.01.01 only after explicit author acceptance and successful live playback/accessibility verification; otherwise use a candidate refinement subrelease or request approval of an alternative.
