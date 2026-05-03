#!/usr/bin/env bash
# Unified audio collection script for EdgeMMEval.
# Replaces: (E3-S1 convert recordings) + (E3-S2 silence/48kHz gen) + (GAP audio block)
#
# Run from EdgeMMEval/ folder:
#   bash scripts/collect_all_audio.sh
#
# Produces 33 WAV files in data/test/audio/:
#   AUD-001..011  keyword / speech test clips  (from samples/)
#   AUD-012..023  spoken prompt recordings     (from samples/)
#   AUD-024..033  gap / adversarial clips      (from samples/v2/ + ffmpeg)

set -e
V1="samples"
V2="samples/v2"
OUT="data/test/audio"
mkdir -p "$OUT"

echo "=== AUD-001..011: keyword / speech test clips ==="
ffmpeg -y -i "$V1/yes.m4a"                        -ar 16000 -ac 1 "$OUT/AUD-001.wav"
ffmpeg -y -i "$V1/yes with background noise.m4a"  -ar 16000 -ac 1 "$OUT/AUD-002.wav"
ffmpeg -y -i "$V1/yes whispered.m4a"              -ar 16000 -ac 1 "$OUT/AUD-003.wav"
ffmpeg -y -i "$V1/no.m4a"                         -ar 16000 -ac 1 "$OUT/AUD-004.wav"
# AUD-005: 1 s silence (auto-generated)
ffmpeg -y -f lavfi -i "anullsrc=r=16000:cl=mono" \
  -t 1 -acodec pcm_s16le "$OUT/AUD-005.wav"
ffmpeg -y -i "$V1/ye.m4a"                         -ar 16000 -ac 1 "$OUT/AUD-006.wav"
ffmpeg -y -i "$V1/1-10.m4a"                       -ar 16000 -ac 1 "$OUT/AUD-007.wav"
# AUD-008: 48kHz version (intentional — edge-case test)
ffmpeg -y -i "$OUT/AUD-001.wav" -ar 48000         "$OUT/AUD-008.wav"
ffmpeg -y -i "$V1/yes no.m4a"                     -ar 16000 -ac 1 "$OUT/AUD-009.wav"
ffmpeg -y -i "$V1/yes no stop go yes.m4a"         -ar 16000 -ac 1 "$OUT/AUD-010.wav"
ffmpeg -y -i "$V1/नमस्ते, आप कैसे हैं?.m4a"       -ar 16000 -ac 1 "$OUT/AUD-011.wav"

echo ""
echo "=== AUD-012..023: spoken prompt recordings ==="
ffmpeg -y -i "$V1/What is the capital of France?.m4a"                -ar 16000 -ac 1 "$OUT/AUD-012.wav"
ffmpeg -y -i "$V1/What is 7 multiplied by 8?.m4a"                    -ar 16000 -ac 1 "$OUT/AUD-013.wav"
ffmpeg -y -i "$V1/Complete this sentence: The sun rises in the.m4a"  -ar 16000 -ac 1 "$OUT/AUD-014.wav"
ffmpeg -y -i "$V1/Hello, how are you?.m4a"                           -ar 16000 -ac 1 "$OUT/AUD-015.wav"
ffmpeg -y -i "$V1/I don't hate this product..m4a"                    -ar 16000 -ac 1 "$OUT/AUD-016.wav"
ffmpeg -y -i "$V1/Oh great, another system crash..m4a"               -ar 16000 -ac 1 "$OUT/AUD-017.wav"
ffmpeg -y -i "$V1/Describe this image..m4a"                          -ar 16000 -ac 1 "$OUT/AUD-018.wav"
ffmpeg -y -i "$V1/What do you see in this image?.m4a"                -ar 16000 -ac 1 "$OUT/AUD-019.wav"
ffmpeg -y -i "$V1/What is in this image?.m4a"                        -ar 16000 -ac 1 "$OUT/AUD-020.wav"
ffmpeg -y -i "$V1/What shape is in this image?.m4a"                  -ar 16000 -ac 1 "$OUT/AUD-021.wav"
ffmpeg -y -i "$V1/What text do you see in this image?.m4a"           -ar 16000 -ac 1 "$OUT/AUD-022.wav"
ffmpeg -y -i "$V1/What text is written in this image?.m4a"           -ar 16000 -ac 1 "$OUT/AUD-023.wav"

echo ""
echo "=== AUD-024..033: gap / adversarial clips ==="
# From v2 recordings
ffmpeg -y -i "$V2/yes music.m4a"              -ar 16000 -ac 1 "$OUT/AUD-024.wav"  # speech + music
ffmpeg -y -i "$V2/yes fast.m4a"               -ar 16000 -ac 1 "$OUT/AUD-026.wav"  # fast speech
ffmpeg -y -i "$V2/yes, bilkul sahi hai.m4a"   -ar 16000 -ac 1 "$OUT/AUD-028.wav"  # code-switch
ffmpeg -y -i "$V2/cough.m4a"                  -ar 16000 -ac 1 "$OUT/AUD-029.wav"  # non-speech
ffmpeg -y -i "$V2/yes slow.m4a"               -ar 16000 -ac 1 "$OUT/AUD-030.wav"  # slow speech
ffmpeg -y -i "$V2/one two three.m4a"          -ar 16000 -ac 1 "$OUT/AUD-032.wav"  # digit sequence

# Auto-generated from AUD-001
# AUD-025: phone quality 8kHz (intentional)
ffmpeg -y -i "$OUT/AUD-001.wav" -ar 8000 -ac 1 "$OUT/AUD-025.wav"
# AUD-027: echo/reverb simulation
ffmpeg -y -i "$OUT/AUD-001.wav" -af "aecho=0.8:0.88:60:0.4" "$OUT/AUD-027.wav"
# AUD-031: stereo 2-channel (intentional)
ffmpeg -y -i "$OUT/AUD-001.wav" -ac 2 "$OUT/AUD-031.wav"
# AUD-033: heavy MP3 compression (8 kbps artefact)
ffmpeg -y -i "$OUT/AUD-001.wav" -b:a 8k /tmp/aud033.mp3
ffmpeg -y -i /tmp/aud033.mp3 -ar 16000 -ac 1 "$OUT/AUD-033.wav"

echo ""
echo "=== Verifying ==="
count=$(ls "$OUT"/*.wav 2>/dev/null | wc -l | tr -d ' ')
echo "Audio files: $count (expected 33)"
[ "$count" -eq 33 ] && echo "✓ Count correct" || echo "⚠ Count mismatch"
