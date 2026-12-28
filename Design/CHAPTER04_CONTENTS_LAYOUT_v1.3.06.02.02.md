# Compact contents layout

Archived PyData theme defines `--pst-sidebar-secondary:17rem`; Sphinx Book Theme uses `max-width:calc(100% - var(--pst-sidebar-secondary))` on the article container at 1200 CSS px. Outer 88 rem page cap retained (changing it would also alter percentage-based primary sidebar). Independent `_static/etamu-contents-layout.css` relies on theme static CSS discovery (observed for `mycss.css` in archived rendered page); hosted test requires exactly one registered stylesheet. No existing CSS or configuration overwritten, including unavailable intermediate code-wrap patches.

Desktop only: 240 px secondary sidebar, .85 rem link font, 1.35 line height, 12 px inline padding, .65 rem nested indentation, compact link padding. No changes to colors, focus, active state, mobile drawer or interactive source. Long headings wrap. Actual gain at 16 px root is 32 px; larger root font sizes can yield a different gain. Prior 10% estimate was illustrative.

Author accepted all five F03/F04 criteria with no revisions. Six exact SHA-256 fingerprints cover generator, model and four candidate files. Existing Chapter 3 manifest untouched. New independent check additive to workflow. Candidate integration deferred. Hosted acceptance requires fresh build, stylesheet registration, responsive layout and existing browser gates, plus visual review. No deployment authorized.
