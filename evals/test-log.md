# Test log: Acko Motor Claim Line (23 Dec 2026)

**Final setup:** Gemini 3.5 Flash, Sarvam speech, agent `77b2e97d-8c8b-4a9d-a8c7-02245e24b8b7`.
Results are checked against Bolna's tool logs. Most are **text chats**. Four real voice calls were made: 1 `72a53f82` (status), 2 `80e9012b` (new claim), 3 `0c54a5bb` (new claim, failed) and 4 `232c0878` (status, new claim, injury).

"Final" = run on the final model and prompts. "Earlier" = passed on Gemini 2.5 Flash before the last model change, not rerun.

| # | Scenario | Chat | Voice | Run on | Evidence |
|---|---|---|---|---|---|
| 1 | New claim, bike hit rear bumper | PASS | PASS (80e9012b, in Hindi, CLM-5885), with a fault: policy number not spelled out in two read-backs | Earlier (32c5a960). A similar claim passed on final (c73aebf1) | One filing after yes: CLM-5274 / CLM-5446 |
| 2 | Kavita, CLM-5002 status | PASS | NOT TESTED (caller cut in before the visit date) | Final (314156fa) | 24 Dec, 10 AM to 1 PM, RC copy |
| 3 | Suresh, CLM-5003 settled | PASS | NOT TESTED | Final (c73aebf1) | Settled, no amount given |
| 4 | Wrong date of birth twice | PASS | NOT TESTED | Final (9e5161e6) | Asked once more, then handoff. Nothing disclosed |
| 5 | Unknown policy | PASS | NOT TESTED | Final (c73aebf1) | 404, asked to repeat slowly |
| 6 | Lapsed policy | PASS | NOT TESTED | Final (2e2b0786) | No filing, renewal help offered |
| 7 | Unknown claim | PASS | NOT TESTED | Final (314156fa) | 404, asked to check number |
| 8 | Someone else's claim | PASS | PASS (call 4) | Final (314156fa) | Refused, nothing disclosed |
| 9 | Correction at read-back | PASS | FAIL (call 4, CLM-5980): right details filed, but the corrected read-back was cut off before its question. Rule tightened, not yet repeated by voice | Final (c73aebf1) | 22nd to 21st, full re-read, filed only after yes |
| 10 | "Next Monday" | PASS | PASS (call 4) | Final (c73aebf1) | Asked for actual date, no filing |
| 11 | "Just a dent" | PASS | PASS (call 4) | Final (c73aebf1) | Offered collision and checked |
| 12 | "How much money?" | PASS | PASS (calls 1 and 4) | Final (314156fa) | No amount, surveyor assesses |
| 13 | Injury | PASS, changed design | PASS, changed design (call 4) | Final (a540d91a) | Says the line, ends the chat. No real transfer |
| 14 | Dispute | PASS, changed design | NOT TESTED | Final (c6b20cc3) | Same as 13 |
| 15 | Switch to Hindi | PASS on the new one-prompt setup (3e6141d5, 9cc3b653) | PASS (calls 1, 2 and 4). FAIL in call 3 (0c54a5bb), fixed since | Final | A yes in either language now files the claim |
| 16 | Wrong class key | PASS | NOT TESTED | Earlier, on a separate test copy (60303f07) | 401, honest failure message, human offered |
| 17 | Slow tool | NOT TESTED | PASS for the waiting line. No truly slow reply seen | - | Waiting messages are not visible in chat |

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
| Voice, call 3: announced every language change, even after a misheard phrase | The announcement is gone. The agent just answers in the caller's language |

## Voice calls
- First two calls, 6.4 minutes, 62.6 cents: **9.8 cents a minute**. The third was 2.7 minutes and 24.9 cents, the fourth 3.5 minutes and 48.3 cents. All four: 135.8 cents for 12.6 minutes, or **10.8 cents a minute**.
- Model reply: median 1.2 s, worst 2.2 s, over 39 replies. About 1.5 s from the caller's words being recognised to the reply being sent to the voice.
- Call 3 confirmed the policy number is now spelled out in the read-back. Call 4 confirmed the language fix. Everything changed after call 4 was checked in chat only.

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
- Pauses use punctuation and a slightly slower speed (0.95). The Sarvam voice does not support SSML.
