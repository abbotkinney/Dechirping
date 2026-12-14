# Reversible Hymn / Chirp files

Contents:
- `hymn_chirp.html` — standalone browser tone generator.
- `decode_wav.py` — standard-library Python decoder for 16-bit PCM WAV recordings.

## Use
Open `hymn_chirp.html` in a browser, choose audible or near-ultrasonic mode and direction, then press **Play sequence**. Record the sound as 16-bit PCM WAV. Run:

```sh
python decode_wav.py capture.wav
```

Use `--audible` for audible mode.

## Important corrections and limits
- The square is a 4x4 upside-down magic square whose rows, columns, and two main diagonals sum to 264. Its transformed 180-degree reading is calculated explicitly.
- The packed LUT is calculated from the stated formula; some LUT bytes in the pasted AI Mode answer did not match that formula. These files use the calculated values.
- The 264 sum is a property of the original two-digit square, **not** a checksum for arbitrary audio or transmitted packets. Use a CRC for transport integrity.
- Audio tones are not BLE or LoRa RF. BLE uses 2.4 GHz radio and LoRa uses sub-GHz radio; these files only generate/decode acoustic audio. A separate radio bridge and a valid device-specific protocol implementation are needed for RF.
- Near-18–19 kHz playback/recording is hardware-dependent. Many phone speakers, microphones, and audio paths attenuate this range. A 48 kHz sample rate has a 24 kHz Nyquist limit, but does not guarantee usable response at 19 kHz.
- No Arduino/ESP32 sketch is included because the pasted sketch has an undeclared `advData` variable and uses a generic LoRa API that is not a verified SX1262 configuration. It should not be treated as buildable firmware.

## Validation status
This is a research experiment. The source files are included; an actual phone speaker-to-microphone recording path has not been validated.
