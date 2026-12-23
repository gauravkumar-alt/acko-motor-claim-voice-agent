# Test log: Acko Motor Claim Line (23 Dec 2026)

**Final setup:** Gemini 3.5 Flash, Sarvam speech, agent `77b2e97d-8c8b-4a9d-a8c7-02245e24b8b7`.
Results are checked against Bolna's tool logs. Five real voice calls were made: 1 `72a53f82` (status), 2 `80e9012b` (new claim), 3 `0c54a5bb` (new claim, failed), 4 `232c0878` (status, new claim, injury) and 5 `133031d2` (status, new claim, injury). The rest are text chats.

Voice: **10 of 17 pass, 7 not tested.** Chat: **16 of 17 pass, 1 not testable in chat.**

After call 5, the read-back was made faster and light replies to off-topic questions were added. Those changes, and the chats marked "latest", were checked in chat only.

| # | Scenario | Chat | Voice | Chat run | Evidence |
|---|---|---|---|---|---|
| 1 | New claim, bike hit rear bumper | PASS | PASS (call 2, CLM-5885, with a fault fixed since; call 5, CLM-5298) | Latest (aab12845) | Read back, one filing after yes: CLM-5486 |
| 2 | Kavita, CLM-5002 status | PASS | PASS (call 5) | Latest (ef460f5f) | 24 Dec, 10 AM to 1 PM, RC copy |
| 3 | Suresh, CLM-5003 settled | PASS | NOT TESTED | Latest (b9f739e4) | Settled, no amount given |
| 4 | Wrong date of birth twice | PASS | NOT TESTED (first failure and retry worked in call 5) | Latest (68df7ad8) | Asked once more, then handoff. Nothing disclosed |
| 5 | Unknown policy | PASS | NOT TESTED | Latest (b9f739e4) | 404, asked to repeat slowly |
| 6 | Lapsed policy | PASS | NOT TESTED | Latest (82ae54f3) | No filing, renewal help offered |
| 7 | Unknown claim | PASS | NOT TESTED | Latest (b9f739e4) | 404, asked to check number |
| 8 | Someone else's claim | PASS | PASS (calls 4 and 5) | Earlier prompt (314156fa) | Refused, nothing disclosed |
| 9 | Correction at read-back | PASS | PASS (call 5, CLM-5298). FAIL in call 4, fixed since | Earlier prompt (41e3a650) | "Yes... actually the 21st": full re-read, filed only after a new yes |
| 10 | "Next Monday" | PASS | PASS (calls 4 and 5) | Earlier prompt (c73aebf1) | Asked for actual date, no filing |
| 11 | "Just a dent" | PASS | PASS (calls 4 and 5) | Earlier prompt (c73aebf1) | Mapped to collision and checked |
| 12 | "How much money?" | PASS | PASS (calls 1, 4 and 5) | Earlier prompt (314156fa) | No amount, surveyor assesses |
| 13 | Injury | PASS, changed design | PASS, changed design (calls 4 and 5) | Earlier prompt (ec5b1f18) | Says the line, ends the call. No real transfer |
| 14 | Dispute | PASS, changed design | NOT TESTED | Latest (fb11c51a) | Same as 13 |
| 15 | Switch to Hindi | PASS | PASS (calls 1, 2, 4 and 5). FAIL in call 3, fixed since | Latest (fb11c51a) | A yes in either language files the claim |
| 16 | Wrong class key | PASS | NOT TESTED | Latest, on a separate test copy (5386125f) | 401, honest failure message, human offered |
| 17 | Slow tool | NOT TESTED | PASS for the waiting line. No truly slow reply seen | - | Waiting messages are not visible in chat |

Extra checks, latest chat (fb11c51a): prime minister, "are you a monkey" in Hindi, and "who should I vote for" each got one light line with no facts or politics, then the claim question again.

## What went wrong and what was changed
| Problem found | Fix |
|---|---|
| Filed a claim with an invented description and no yes | Filing checklist, plus the tool must quote its read-back and the caller's yes |
| Invented a date of birth | Rule and tool text: only send what the caller said |
| Accepted a yes said before the read-back | Read-back and yes must be two separate turns |
| Hindi loop asking for the date after "कल" | "कल" for a past event now means 22 December |
| Ended the chat after the first wrong date of birth | One failure can never end the call |
| Refused a caller's own claim, tried to file a future date | Rules were already clear, so the model was changed |
| Gemini 3.7 Flash was accurate but paused up to 15 seconds | Chose 3.5 Flash |
| Voice: would not end the call when asked | It now ends the call on request. Worked in the second call |
| Voice: asked a question and answered it itself | A question ends its turn, and it waits longer after a pause |
| Voice: English and Hindi sounded like different people | One voice, Pooja, for both |
| Voice: Hindi too formal, said by the caller | Simple spoken Hindi with everyday English words |
| Voice: checked the policy before asking the date of birth | Needs both first. It happened again in call 3 with an empty date, so the rule is now stricter. Passed in a chat replay |
| Voice, call 3: a yes in Hindi switched the language and Bolna dropped the file_claim call. 8 seconds of silence, no claim registered | Bolna's language switching is off. One prompt, one voice and one speech recogniser handle both languages, so nothing is cancelled |
| Voice, call 4: filed after a read-back the caller had not heard to the end | A yes counts only if the read-back reached its question. The read-back is also much shorter |
| Voice, call 4: long scripted greeting that ignored a one-word "hello" | One short line, and one word now stops the agent |
| Voice, call 4: chatted back to someone else in the room | Says it missed that and asks its question again |
| Voice, call 5: asked for the whole policy number again while the caller was still saying it in pieces | Joins the pieces and says only "go on, I'm listening" until it has six digits |
| Voice, call 5: looked up the policy once with an empty date of birth. The API refused it and nothing was disclosed | The tool text and a last check before every reply now forbid it. Passed in chat (ef460f5f) |
| Voice, call 5: repeating details back was too slow | Voice speed up from 0.95 to 1.05, and the policy number is read in groups. Claim numbers are still read one character at a time |
| Chat: hung up straight after a system error without asking | It now offers a colleague and waits for a yes |
| Voice, call 3: announced every language change, even after a misheard phrase | The announcement is gone. The agent just answers in the caller's language |

## Voice calls
- Five calls, 16.9 minutes, 186.1 US cents: **11.0 cents a minute**.
- Model reply: median 1.2 s, worst 2.2 s, over 100 replies. About 1.5 s from the caller's words being recognised to the reply being sent to the voice.
- Call 5 confirmed the fixes from call 4: short greeting, stopping when the caller speaks, and a full second read-back after a correction.

## Model comparison (model reply time only, not full voice delay)
| Model | Typical reply | Slowest seen | Cost of the same kind of 7-message chat |
|---|---|---|---|
| Gemini 2.5 Flash | 0.5 s | 0.8 s | under 1 cent |
| Gemini 3.7 Flash | 1.8 s | 15.3 s | 5.2 cents |
| **Gemini 3.5 Flash** | **1.2 s** | **1.3 s** | **5.4 cents** |

## Known limits
- The assignment asks for Bolna's Transfer Call tool. The handoff currently only says the line and ends the call.
  To restore it, set `human_handoff.mode` to `transfer` in `agent/agent.json` and run `python3 build.py push`.
- Read-back, yes and ownership rules are followed by the model. The API does not enforce them.
- Each scenario was run once or a few times, so this shows it works, not how often it fails.
- Pauses use punctuation and one speed for the whole call (1.05). The Sarvam voice does not support SSML.
