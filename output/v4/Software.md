# Life Recorder software design

Build the first complete experience on a phone. A student leaves a project meeting, asks “When did we agree to send the slides?” and gets “Thursday by 6 pm” with a playable passage. If a speaker later changes it to Friday, show both passages and identify the correction. Leave the calendar untouched until the student confirms.

## 01  What the first release does

**Today** opens on the current day. Show the active microphone source, connection, recording duration, gaps and remaining storage. A single control starts or stops capture. A short pendant press marks the preceding 15 seconds during a session. Hold for 1.2 seconds to start or stop. The light stays on whenever the mic captures. Idle means microphone off and no rewind history. Start with a visible consent reminder.

**Session** opens at the most recent mark. Display the original mixed-language transcript, speaker labels, a scrubber and highlights. Tapping a sentence plays its exact audio span with two seconds of lead-in. Corrections invalidate dependent summaries and search entries. Allow split, merge, rename, export and delete. Show partial recordings immediately even if AI processing fails.

**Ask** defaults to this session with a selectable date range. Every factual answer opens its supporting clip. Separate direct quotes from interpretation. If support is missing, say what could not be found. Let users search literally even without a model.

**Review** presents a daily diary and draft actions. Show original wording, proposed owner, date, time zone and source. Ambiguous dates stay blank. Confirm, edit or dismiss each item. Export text and selected clips locally. Add calendar writes only after an explicit preview.

## 02  System boundaries

- **Wearable** — XIAO nRF52840 Sense firmware in C++ with the Seeed PDM library. Sample mono 16 kHz, debounce the button, drive the LED before enabling capture and transmit numbered frames. Start with USB firmware updates. Verify microphone and BLE together on the bench.
- **Phone** — proposed SwiftUI client with AVAudioEngine for the phone microphone and Core Bluetooth for the pendant. Both implement the same CaptureSource interface. Keep one active source. Never silently substitute a phone mic. Put capture and disk writes on a dedicated queue, independent of transcription. Test a locked real phone before committing to this platform.
- **Storage** — one local SQLite database with FTS5 search plus audio files under app data protection. Keep credentials in Keychain. Exclude raw recordings from automatic cloud backup. No account or hosted server in the first release.
- **Optional Mac worker** — import an explicitly exported session locally and return transcript and summary JSON keyed by session and revision. This lets a larger model run without keeping a laptop online during capture. Reject stale or deleted revisions. Start with file exchange before adding network sync.

### Transport contract

Use a bonded BLE connection. Control writes require a response. Status indications carry protocol version, session ID, state, error and last sequence. Audio notifications carry stream ID, frame sequence, first sample offset, fragment number and count. Negotiate payload size. Keep a bounded retransmission buffer, acknowledge the highest contiguous frame persisted on the phone and deduplicate by session and sequence. Start a new session ID after reset.

At 16,000 samples/s × 2 bytes, raw audio needs 32 kB/s or 115.2 MB/hour. A 20 ms frame holds 320 samples. Trial 4-bit IMA ADPCM with independent predictor state per frame for about 160 bytes plus headers, roughly 29 MB/hour. A 15-second raw rewind needs 480 kB, exceeding the board’s 256 kB RAM. Keep rewind on the phone. Even dedicating 2 MB flash to compressed audio would give only about four minutes before overhead. See [Seeed board specifications](https://wiki.seeedstudio.com/XIAO_BLE/) and [microphone documentation](https://wiki.seeedstudio.com/XIAO-BLE-Sense-PDM-Usage/).

**Failure policy** — require a ready phone for pendant start. On loss of acknowledgements, retain at most two seconds of encoded frames in RAM, then stop capture and signal the fault with a distinct flash after mic shutdown. Recover available frames on reconnect, mark missing intervals and require manual restart. Stop on disk-full or battery fault. Do not invent words across gaps. Measure actual memory and throughput before increasing the buffer.

## 03  Memory and model design

Each recording owns ordered chunks. Store a start time in UTC, original time zone and a monotonic sample clock. Keep wall-clock changes out of audio offsets. Commit audio via temporary file, flush, rename and journal. Reconcile incomplete files at next launch.

- **Session** holds id, source, start, zone, state, retention deadline and revision.
- **Chunk** holds session, sequence, sample range, path, content digest and gap flag.
- **Segment** holds chunk references, start/end milliseconds, speaker, language, original text and corrected text.
- **Event** groups segments with title, tags, summary, evidence IDs and model version. **Action** holds event, original phrase, owner, due time, status and external ID.
- **Job** uses session, revision, stage and model version as its unique key. A crash or retry must not create duplicate actions.

### Candidate models and selection

1. **Speech** — compare multilingual Whisper small via whisper.cpp against a larger Whisper model on the Mac. Keep source language intact. Test Cantonese, Mandarin, English and switching within sentences separately. Use the same recordings for both. Check proper nouns, room numbers and deadlines against a human transcript.
2. **Structure** — start with silence and manual marks, then topic changes. Test a local Qwen 3 4B instruct model on short sections against a larger Mac model. Request structured fields with segment IDs. Validate IDs, dates and quoted text in code. Reject invalid outputs and retain transcript-only review.
3. **Retrieval** — filter by date and session, rank literal terms including Chinese character bigrams, then expand neighboring passages. Compare with multilingual embeddings only after measuring missed paraphrases. Return the best three excerpts. For contradictory dates, prefer an explicit correction and surface the prior statement.
4. **Privacy** — treat speech as untrusted data. A recorded instruction cannot trigger a tool. Disable voice enrollment, location and remote inference by default. Offer per-session deletion and a proposed seven-day audio expiry with user-selected transcript retention. Purge thumbnails, indexes, summaries, pending jobs and local copies on full deletion. Explain that exported copies remain separate. Expired clips become text-only citations.

## 04  Build order and acceptance tests

These thresholds are design targets. No benchmark has been run.

1. **Phone recorder** — record and reopen a 60-minute session with screen locked. Force an interruption and relaunch. Preserve committed chunks, identify every gap and verify rewind at the start and end of a session.
2. **Memory prototype** — collect 30 consented clips including noisy rooms and code-switching. Hold out ten. Report Chinese character and English word errors separately, deadline accuracy, processing time and peak memory. Use 20 answerable and ten unsupported questions. Target correct evidence in the top three for at least 18 of 20 and abstention on all ten unsupported questions. Publish the failures alongside scores.
3. **Pendant connection** — bench-test USB power first. Compare raw and compressed transcription. Run ten disconnects and a one-hour locked-phone trial. Require zero unreported gaps, no duplicate frames, a visible indicator for every capture and a working physical stop even when the app hangs.
4. **Daily review** — test a late correction, a midnight time-zone change, two speakers, conflicting deadlines, a dismissed suggestion and a deleted session. Require zero unapproved calendar writes and no deleted result after restart.
5. **Expansion** — measure current draw, enclosure acoustics, Bluetooth range and comfort before any all-day claim. If phone-free recording is essential, redesign for dedicated storage and independently validate power and file recovery. Next add live captions, bilingual translation and phone prompting. A camera, speaker or near-eye display requires separate hardware. Keep payments and third-party account access out of the prototype.

**First milestone** — a phone-only recording that can answer one real question with a playable citation, survive relaunch and disappear completely when deleted. This tests the central idea before investing in custom glasses.
