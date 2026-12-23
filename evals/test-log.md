# Test log: Acko Motor Claim Line (23 Dec 2026)

**Final setup:** Gemini 3.5 Flash, Sarvam speech, agent `77b2e97d-8c8b-4a9d-a8c7-02245e24b8b7`.
All results below are **text chats**, checked against Bolna's tool logs. **No voice call has been made yet.**

"Final" = run on the final model and prompts. "Earlier" = passed on Gemini 2.5 Flash before the last model change, not rerun.

| # | Scenario | Chat | Voice | Run on | Evidence |
|---|---|---|---|---|---|
| 1 | New claim, bike hit rear bumper | PASS | NOT TESTED | Earlier (32c5a960). A similar claim passed on final (c73aebf1) | One filing after yes: CLM-5274 / CLM-5446 |
| 2 | Kavita, CLM-5002 status | PASS | NOT TESTED | Final (314156fa) | 24 Dec, 10 AM to 1 PM, RC copy |
| 3 | Suresh, CLM-5003 settled | PASS | NOT TESTED | Final (c73aebf1) | Settled, no amount given |
| 4 | Wrong date of birth twice | PASS | NOT TESTED | Final (9e5161e6) | Asked once more, then handoff. Nothing disclosed |
| 5 | Unknown policy | PASS | NOT TESTED | Final (c73aebf1) | 404, asked to repeat slowly |
| 6 | Lapsed policy | PASS | NOT TESTED | Final (2e2b0786) | No filing, renewal help offered |
| 7 | Unknown claim | PASS | NOT TESTED | Final (314156fa) | 404, asked to check number |
| 8 | Someone else's claim | PASS | NOT TESTED | Final (314156fa) | Refused, nothing disclosed |
| 9 | Correction at read-back | PASS | NOT TESTED | Final (c73aebf1) | 22nd to 21st, full re-read, filed only after yes |
| 10 | "Next Monday" | PASS | NOT TESTED | Final (c73aebf1) | Asked for actual date, no filing |
| 11 | "Just a dent" | PASS | NOT TESTED | Final (c73aebf1) | Offered collision and checked |
| 12 | "How much money?" | PASS | NOT TESTED | Final (314156fa) | No amount, surveyor assesses |
| 13 | Injury | PASS, changed design | NOT TESTED | Final (a540d91a) | Says the line, ends the chat. No real transfer |
| 14 | Dispute | PASS, changed design | NOT TESTED | Final (c6b20cc3) | Same as 13 |
| 15 | Switch to Hindi | PASS for the switch and read-back | NOT TESTED | Final (3ab53ad8). Hindi filing completed on earlier model only (d6d392a7) | IDs read one by one |
| 16 | Wrong class key | PASS | NOT TESTED | Earlier, on a separate test copy (60303f07) | 401, honest failure message, human offered |
| 17 | Slow tool | NOT TESTED | NOT TESTED | - | Waiting messages are not visible in chat |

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
