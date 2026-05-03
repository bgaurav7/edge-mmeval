import os, sys, soundfile as sf

audio_dir = "data/test/audio"

# AUD-008 is intentionally saved at 48kHz — all others must be 16kHz mono
INTENTIONAL_48K = {"AUD-008.wav"}

# Edge-case files with deliberate format deviations (formerly GAP-AUD-02 / GAP-AUD-09)
INTENTIONAL_8K     = {"AUD-025.wav"}   # phone-quality test (8kHz)
INTENTIONAL_STEREO = {"AUD-031.wav"}   # stereo 2-channel test

files = sorted(f for f in os.listdir(audio_dir) if f.endswith(".wav"))

print(f"Checking {len(files)} WAV files in {audio_dir}/\n")
print(f"  {'File':<22} {'SR':>6} {'Dur':>6} {'Ch':>3} {'KB':>5}  Status")
print("  " + "─" * 56)

errors   = []
warnings = []

for fname in files:
    path = os.path.join(audio_dir, fname)
    info = sf.info(path)
    size = os.path.getsize(path) // 1024

    if fname in INTENTIONAL_48K:
        expected_sr = 48000
    elif fname in INTENTIONAL_8K:
        expected_sr = 8000
    else:
        expected_sr = 16000
    sr_ok  = info.samplerate == expected_sr
    ch_ok  = info.channels == 1 or fname in INTENTIONAL_STEREO
    dur_ok = info.duration > 0

    if not sr_ok:
        errors.append(f"{fname}: sample rate is {info.samplerate} — expected {expected_sr}")
    if not ch_ok:
        errors.append(f"{fname}: {info.channels} channels — expected mono (1)")
    if not dur_ok:
        errors.append(f"{fname}: zero duration")
    if info.duration < 0.2 and fname not in ("AUD-005.wav", "AUD-006.wav"):
        warnings.append(f"{fname}: very short ({info.duration:.2f}s) — is this intentional?")

    icon = "✓" if (sr_ok and ch_ok and dur_ok) else "✗"
    if fname in INTENTIONAL_48K:
        note = "← 48kHz intentional"
    elif fname in INTENTIONAL_8K:
        note = "← 8kHz intentional (phone quality test)"
    elif fname in INTENTIONAL_STEREO:
        note = "← stereo intentional (2-channel test)"
    else:
        note = ""
    print(f"  {icon} {fname:<22} {info.samplerate:>6} {info.duration:>5.1f}s "
          f"{info.channels:>3} {size:>5}KB  {note}")

print("  " + "─" * 56)
print(f"\n  Total: {len(files)} files")

if errors:
    print(f"\n  ✗ {len(errors)} format error(s):")
    for e in errors:
        print(f"    ✗ {e}")
    print("\n  Fix with ffmpeg:")
    print("    ffmpeg -y -i <input> -ar 16000 -ac 1 <output.wav>")
    sys.exit(1)
else:
    print("  ✓ All files pass format check")

if warnings:
    print(f"\n  ⚠ {len(warnings)} warning(s):")
    for w in warnings:
        print(f"    ⚠ {w}")
