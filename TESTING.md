# Testing ResumeLens

Run `python -m unittest discover -s tests -v` twice without cleaning generated data.

| Test | Evidence |
|---|---|
| Good / poor / weird acceptance | Excellent sample scores above 85, poor below 15, odd spaced ALL-CAPS format parses higher than poor. |
| Fields | Excellent resume has email/phone and experience; spaced skills heading is detected. |
| Skill feedback | Missing MLOps on good and missing Machine Learning on poor are checked deliberately. |
| Formats | Text-bearing generated PDF and DOCX samples extract readable text. |
| Report | Product report starts `%PDF-` and has nontrivial bytes. |
| UI/API | Light first paint, theme control, JSON analysis, Unicode filename upload, target selection. |
| Defensive paths | Tiny input, no-skills resume, fake/scanned PDF, and repeated analysis are handled. |

Manual torture: try the 10-page/chaotic layout equivalent with pasted content, an image-only PDF, an emoji/unicode filename, empty fields, a huge file, then a normal sample. The UI never relies on an unbounded background job.
