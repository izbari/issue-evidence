# Issue Evidence pilot · 5 December 2026

**Decision:** For repeated lines in YouTube auto-captions, test the existing yt-dlp postprocessor before building another converter. A separate report about two different lines displayed at the same time needs a different acceptance test.

| Source | First-hand evidence | Interpretation |
| --- | --- | --- |
| [LaazV, yt-dlp #1734](https://github.com/yt-dlp/yt-dlp/issues/1734) | Describes rolling lines and a workaround with slightly inaccurate timing. | Candidate workflow: preserve timing while collapsing repeated caption lines. |
| [SR-G, same issue](https://github.com/yt-dlp/yt-dlp/issues/1734#issuecomment-2878180054) | Describes encountering duplicate lines and writing a separate solution. | Corroboration from a different account. Other replies include questions and tool recommendations; counting every reply would overstate demand. |
| [ScribbleGhost, Subtitle Edit #10444](https://github.com/SubtitleEdit/subtitleedit/issues/10444) | Two cues with identical time ranges have different words and vertical positions. | Negative control. Removing one as a duplicate would lose dialogue. |

[The srt_fix plugin](https://github.com/bindestriche/srt_fix) documents removal of duplicate YouTube lines, an additional output file, and a limitation with skip-download. This pilot verified the documentation, not the converter's output. A next experiment would compare the plugin on a redistributable rolling-caption sample and check timing and repeated spoken words.

**Replay:** From the skill directory run the two commands in SKILL.md. On the pilot date the search found #1734, and the collector retrieved both issue bodies and all 23 comments on #1734. Passing #1734 twice produced one record. GitHub results can change. Classification and the decision above were made by reading the evidence, not automatically by the Python collector.

**Closest discovery tools:** [local-pain-finder](https://github.com/lucasgogogo/local-pain-finder) describes a local-market research and scoring workflow. [IssueLens](https://github.com/microsoft/IssueLens/blob/main/skills/find-duplicates/SKILL.md) evaluates whether tickets across configured repositories describe the same issue. This prototype combines GitHub evidence collection with a build-or-reuse decision. Independent demand for the skill itself has yet to be demonstrated.

## Alternative tested on 5 December 2026

Ran the standalone CLI from [srt_fix at 3078217](https://github.com/bindestriche/srt_fix/tree/3078217fdd09da75035e73b9a9f2f8179e011c4f). On the three-cue rolling illustration in yt-dlp #1734, it kept each of the three distinct lines once and preserved their start times. The illustration omits its final end time; the test supplied 14 seconds. The first two cues ended one millisecond earlier than their inputs.

As a negative control, converted the [actual VTT attachment in Subtitle Edit #10444](https://github.com/user-attachments/files/26297664/sample.vtt.txt) to SRT with ffmpeg and ran the same CLI. The intermediate SRT had 13 cues and zero reversed intervals. The fixed SRT had 11 cues, four ending one millisecond before they began. The two different lines starting at 41.166 seconds survived as text, but the first ended at 41.165 seconds. This is a distinct layout-conversion problem, outside the plugin's advertised rolling-caption use case. The test covers the CLI, not a live YouTube download or player rendering.

### Replay the attached-file test

Requires Python 3, Git, curl and FFmpeg. Run these commands in an empty directory. The downloaded subtitle stays local.

```sh
git clone https://github.com/bindestriche/srt_fix.git
git -C srt_fix checkout --detach 3078217fdd09da75035e73b9a9f2f8179e011c4f
curl -fL https://github.com/user-attachments/files/26297664/sample.vtt.txt -o sample.vtt
ffmpeg -v error -i sample.vtt sample.srt
python3 srt_fix/srt_fixer_cli.py sample.srt
python3 - <<'PY'
from pathlib import Path
import re
for path in (Path("sample.srt"), Path("sample.fixed.srt")):
    pairs = re.findall(r"(\d\d:\d\d:\d\d,\d{3}) --> (\d\d:\d\d:\d\d,\d{3})", path.read_text())
    print(path.name, len(pairs), "cues,", sum(end < start for start, end in pairs), "reversed")
PY
```
