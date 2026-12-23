# Local operator context (template)

Copy this file to `.kiro/local.md` and fill it in. `.kiro/local.md` is in `.gitignore`: it is for paths on your own machine and must never be committed.

An AI assistant reads `.kiro/context.md` first, then this file if it exists.

## Where cases live
- Private case root: `<absolute path to the folder that holds client folders>`
- Layout: `<case root>/<client>/<topic>/` with the transcript, `event-horizon.json` and `case-frame.json`

## Branding for reports
- Logo: `<absolute path to logo.png>` (pass with `--logo`)
- Prepared by (put in each frame's `meta.prepared_by`): name, organization, email, links

## Other private references
- Earlier reports and scripts for a client: `<path>`
- Tax or domain references used in the "references" section: `<path or URL>`

## Commands
```
python3 pipeline/run_all.py --dir "<case folder>" --logo "<logo path>"
```
