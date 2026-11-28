# FAST LIVE — Cloud MP4 test

This repository contains a minimal GitHub Actions test that renders a real MP4 in GitHub's cloud runner. It does not publish to YouTube and does not need API keys.

## Run from Android

1. Open the repository on GitHub.
2. Open the Actions tab.
3. If GitHub asks, enable workflows for this repository.
4. Select FAST LIVE - Cloud MP4 test.
5. Tap Run workflow, then confirm.
6. When the run finishes successfully, open it and download the fastlive-cloud-test artifact.

## What this test verifies

- A GitHub-hosted Ubuntu runner starts.
- FFmpeg renders a 15-second vertical 1080×1920 MP4.
- FFprobe can read the generated video.
- GitHub stores the MP4 as a downloadable artifact for 2 days.

## Costs and limits

The workflow is manual only (workflow_dispatch): it does not run on a schedule and does not publish anything. GitHub Actions usage may be subject to account plan limits. Check Settings → Billing and licensing → Usage before enabling any paid extra usage. Do not add a payment method or enable paid overages for this test.

## Scope

The first workflow is a cloud-rendering proof of concept. The separate English voice-over workflow is configured but must still be executed and verified; neither workflow publishes to YouTube.


## English voice-over pipeline test

A second cloud workflow tests an English neural voice-over and combines it with a vertical MP4. It uses Piper TTS and the LibriTTS-R voice model. The upstream model card is downloaded into the artifact for manual licence and attribution review. Commercial-use rights are not assumed; verify the model and underlying voice-data terms before any commercial deployment.

The workflow is manual only (`workflow_dispatch`); it does not run automatically. It does not publish to YouTube and requires no API key or payment method. GitHub Actions plan limits still apply.

Run: Actions → FAST LIVE - English voice and MP4 test → Run workflow.

The narration is currently a prepared test script, not AI-generated copy. This verifies neural TTS and video assembly only; automated AI script generation remains a separate step.


## Four-scene FAST LIVE Short

The workflow `FAST LIVE - Four-scene Short` renders an original four-scene vertical video with English Piper narration and motion-graphic typography. It uses generated color backgrounds and text only; it does not use stock footage, external images, AI-generated editorial scripts, or YouTube publishing.

- Script: `scripts/render-short.sh`
- Workflow: `.github/workflows/multi-scene-short.yml`
- Trigger: manual dispatch or a push that changes the renderer/workflow files.
- Output: `output/short/fastlive-four-scene-short.mp4`
- Artifact: `fastlive-four-scene-short`, retained for 2 days.

The workflow is configured and will run on the workflow-file push. Do not treat it as verified until its run logs, MP4 streams, and uploaded artifact have been inspected. No publishing step is included.


## Export standard for YouTube Shorts and TikTok (2026-11-28)

The production export profile is **MP4, 1080×1920 (9:16), H.264, yuv420p, AAC, constant 30 FPS (CFR), faststart**. TikTok rejected the first comic pilot at 15 FPS (reported supported range: 23–60 FPS); YouTube published it. `scripts/render.py` now renders at 30 FPS, normalizes final scene timing, and rejects incorrect frame rates, dimensions or codecs with ffprobe before delivering the output. The older voice-based test scripts already request 30 FPS and remain historical tests, not the current comic format.

For externally rendered comic shorts (original illustrations, readable Italian speech balloons, original/licensed music, no voice, no product advertising), apply the same export profile before scheduling, e.g.:

```bash
ffmpeg -i comic-source.mp4 -vf "fps=30,scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p" -r 30 -fps_mode cfr -c:v libx264 -preset veryfast -crf 21 -c:a aac -b:a 128k -movflags +faststart comic-social.mp4
ffprobe -v error -show_entries stream=codec_type,codec_name,pix_fmt,width,height,r_frame_rate,avg_frame_rate -of json comic-social.mp4
```

Require both frame-rate fields to be 30/1 and both video/audio streams to be present. Do not publish a file that fails validation. The renderer update does not itself configure automatic social publishing or replace the legacy voice-based storyboard with a comic generator.
