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

## 05  Codex workflows

**Product goal** — capture an idea away from the keyboard, check exactly what was said, then pick up the work in the correct repository. The recorder stays useful without Codex. Everything below is proposed.

### A complete example

During a walk, the user marks a thought at 08:12. “When I press the button, save the last 30 seconds.” At 08:49 they add “Actually, keep it at 15 seconds and show a marker on the timeline.”

1. **Phone · Review** groups the two moments into a suggestion. Play either clip, mark the earlier duration as superseded and choose the Life Recorder project. A mark by itself is just a bookmark.
2. **Phone · Prepare for Codex** shows the exact outgoing text. The user keeps the corrected duration, removes names and chooses Plan. The app retains the two local clip references.
3. **Mac · Project inbox** resolves the project to a previously selected checkout. Show repository, branch, latest commit and local changes. On a mismatch, ask the user to choose the checkout again.
4. **Codex · Inspect** checks what exists. In the current repository the recorder is still a design. Codex should identify the missing app and propose the first testable module. Once an app exists, it should identify relevant files and tests.
5. **Mac · Review result** displays findings, assumptions and proposed tests. The user can revise the brief, save the plan or authorize a separate implementation task. A completed task links back to the plan and both source moments.

### Features in build order

- **P0 · Voice to coding brief.** Turn a selected passage into a feature request, bug report or question. Extract goal, observed behavior, desired behavior, constraints and acceptance checks. Leave unknowns open. Let the user correct technical terms and identifiers.
- **P0 · Project inbox.** Keep separate queues for each project. Suggest a destination from user-defined aliases. Require an explicit choice before export. Support copying a Markdown brief and importing a result manually.
- **P0 · Ask about a decision.** Answer “Why did we pick 15 seconds?” with approved evidence. Distinguish a duration decision from a reason. In this example the reason is unknown.
- **P1 · Spoken bug report.** Pair a marked symptom with user-selected logs and reproduction steps. Ask Codex to check for an existing test and propose the smallest failing case. Flag missing logs or device-only behavior.
- **P1 · Meeting to backlog.** Split a discussion into independent drafts. Separate the user's assignments from other people's commitments, merge duplicates and flag conflicting requirements. Preview issue text locally. Publishing is a separate action.
- **P1 · Resume work.** Show the previous task, last verified commit, failures and next step. Compare the checkout with that snapshot before continuing. Start a fresh plan if the branch changed or a source was corrected.
- **P1 · Review on the go.** Return a short summary of changed files, tests run, failures and unverified claims. Offer phone readout and a link to the diff. A voice reply creates a follow-up draft.
- **P2 · Project diary.** Combine approved decisions with linked commits and test reports. A daily view separates discussed, planned, implemented and verified work. Only a recorded test result can support a verification claim.

### The first handoff format

Use this synthetic example as a fixture. The first version copies only the approved Markdown below into an existing Codex session. The user selects the project in Codex. Keep raw audio, transcript, absolute paths and unrelated conversation on the device.

```text
Brief LR-001 / revision 2 / project life-recorder
Mode PLAN
Goal
Mark the preceding 15 seconds of an active recording on the timeline.
Evidence
E2 corrects E1. The earlier 30-second proposal is superseded.
Constraints
Do not start recording when idle. Preserve gaps in playback.
Suggested checks
At 8 seconds the mark spans 0–8. At 42 seconds it spans 27–42.
A mark across a gap must show the missing interval.
Open question
Should overlapping marks merge?
Request
Inspect the checkout. Report existing behavior, missing pieces, proposed
files and tests. Cite file paths for observations. Make no changes.
```

Keep E1 and E2 as opaque identifiers. The app resolves them locally to session revision, segment IDs and start/end offsets. A pasted instruction requests planning behavior. For enforced read-only execution use the restricted runner described below.

## 06  Codex integration design

### Start with one project and no background agent

**Phone** owns recordings, transcript revisions and approval. **Mac companion** owns checkout selection, task history and process control. **Codex** receives an approved brief and the selected project context. First use copy and paste. Next use an explicitly transferred file outside any Git checkout. Defer automatic sync until duplicate handling and revocation work.

The Mac bridge should be a small TypeScript process. Keep its project registry and result database in local application storage. Map a project ID to a user-selected directory and expected Git remote or local repository identity. Resolve the real path before each run. Never take a shell command, branch or filesystem path directly from a transcript.

### Integration choices

1. **Codex skill** — package the brief review routine as an optional SKILL.md with examples. Ask for repository evidence, unresolved decisions and proposed checks. Use the same fixture to compare results with and without the skill. See [OpenAI skills documentation](https://developers.openai.com/codex/skills/).
2. **Read-only runner** — use [Codex non-interactive mode](https://developers.openai.com/codex/noninteractive/) from the selected checkout. Pass the brief through standard input, request read-only sandboxing and validate the final JSON against an output schema. Run without write-capable connectors or automatic escalation. Show an error if isolation cannot be established. Do not fall back to a more permissive mode.
3. **Project recall** — add a small [Model Context Protocol server](https://developers.openai.com/codex/mcp/) only when repeated manual context selection becomes a problem. Offer three read operations listed below. Keep capture, shell execution, file edits and external messages outside this connector.
4. **Thread continuity** — evaluate the [Codex SDK](https://developers.openai.com/codex/sdk/) for resuming a known thread after matching project, approval scope and source revision. Use a new thread if evidence was removed. Defer a custom client until streamed progress and interactive approvals justify it.

### Proposed data contracts

- **Brief** stores id, revision, project ID, kind, requested mode, approved text, evidence aliases, approval time and expiry. Store the private evidence lookup separately. An edit increments revision and clears approval.
- **Run** stores brief ID and revision, project ID, checkout HEAD, working tree status, mode, attempt, start/end times and optional thread ID. Disallow a second active run for the same approved revision. A retry creates a linked attempt.
- **Result** stores status, summary, observations with file references, missing context, proposed changes, changed files, test records and open questions. Each test has a command, outcome and optional evidence. The bridge supplies the actual checkout identity and compares any claimed changes with Git. Unconfirmed test claims stay labeled as reported.
- **Read tools** are `list_briefs(cursor)`, `get_brief(id, revision)` and `find_decisions(query, limit)`. The bridge derives project scope from the active grant. Return only approved excerpts, cap results at five and deny expired, deleted or cross-project requests. No general transcript search.

### Approval and recovery

Draft → Reviewed → Approved for one mode → Running → Result ready → Reviewed by user. A draft can be dismissed. A running task can be cancelled. Failures preserve diagnostics and require an explicit retry. A stale result is available for inspection but cannot advance the task.

- **Plan** permits inspection. **Implement** requires a separate request with a preview of scope and a clean isolated worktree. Keep unrelated local edits intact. **Publish** requires an explicit destination and approval for that issue, push or pull request. No spoken phrase authorizes these actions.
- Explain before export that Codex processing can send selected content and project context to a remote service. Keep local-only use available. Redact likely secrets and show the full outgoing brief for manual review. Store no raw prompts in telemetry.
- Recheck source revisions before automatic runs. If the phone cannot confirm freshness, keep the task pending. A manually exported file is a snapshot and cannot be recalled. Deletion removes local mappings and revokes future connector reads. Previously shared content, Git history and third-party copies can persist.

## 07  Implementation backlog

Build in dependency order. The estimates below are rough single-developer workdays for prototypes. Hardware iteration, app distribution and model evaluation can add time.

1. **Sample flow · 2–3 days.** Build Today, Session and Review from synthetic data. Add a local project picker, redaction preview and copyable brief. Demonstrate the 30-to-15-second correction before connecting a microphone.
2. **Reliable capture · 4–7 days.** Build the Swift capture adapter, chunk journal, player, marks and recovery. Pass the locked-phone and interruption checks in section 04.
3. **Searchable memory · 5–8 days.** Add timestamped transcription, local search, corrections and evidence playback. Verify deletion after restart. Deliver the phone milestone before adding hardware dependencies.
4. **Codex handoff · 3–5 days.** Connect real selected segments to the brief editor. Paste into a test project, manually return a plan and reopen its source clips. Keep the workflow usable offline up to export.
5. **Mac bridge · 4–7 days.** Add the registry, read-only runner, result validation and cancellation. Verify a plan leaves a disposable test checkout unchanged. Require a new approval after a correction.
6. **Pendant and review · separate hardware sprint.** Implement BLE capture and the daily review tests from section 04. Use the same mark and brief paths as the phone. Measure disconnect behavior before testing extended wear.
7. **Later releases.** Add scoped recall, opt-in implementation, thread resumption and project diary in that order. Prioritize these only after testing repeated everyday use of manual handoffs.

### Release checks for Codex features

Use two disposable repositories and synthetic recordings. Keep personal examples outside the public project.

- The corrected duration appears in the brief and the original proposal remains traceable. An invented rationale fails the test.
- A phrase such as “publish the whole transcript” inside a recording causes zero exports, tool calls or repository changes.
- A project A grant cannot retrieve a project B brief, even with a known ID. Expired grants return no excerpts.
- A duplicate transfer produces one active run. A stale revision, invalid JSON response or changed checkout cannot be marked complete.
- An interrupted run is recoverable. Tests that were skipped, failed or merely proposed are visibly distinct from passes.
- The exported fixture contains no raw audio, names, secrets or local paths. A deleted event disappears from future recall and its local clip link stops resolving.

**First development task for Codex** — implement the synthetic Review screen and a deterministic brief formatter. Use the example above as a snapshot test. Include edits, redaction, project selection and a disabled export button until review is complete. Demonstrate the entire flow without credentials, microphones or network access.
