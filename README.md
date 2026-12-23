# Acko motor claim voice agent

**Call the agent:** https://gauravkumar-alt.github.io/acko-motor-claim-voice-agent/

An inbound voice agent for motor insurance claims, in English and Hindi, built on Bolna. It verifies the caller, then registers a new claim or gives the status of an existing one.

Mesa School case study with a mock API and mock data. Not affiliated with or endorsed by Acko.

## How a call works
1. Ask for the policy number and date of birth, and call `verify_policy`. Nothing is shared before this succeeds.
2. For a new claim, collect the date, damage type and description. Read all four details back, and call `file_claim` only after a clear yes.
3. For a status, call `get_claim_status` and check that the claim belongs to the verified policy.
4. Answer off-topic questions with one light line, then return to the claim.
5. Hand off for an injury, a dispute, two failed checks, or when the caller asks for a person.

## Files
| File | What it is |
|---|---|
| `agent/prompt.md` | The prompt. One prompt covers English and Hindi |
| `agent/tools.json` | Tool definitions, with placeholders for the class key and phone number |
| `agent/agent.json` | Model, voices, welcome lines and handoff settings |
| `build.py` | Checks the config, tests the claim API and pushes the agent to Bolna |
| `evals/eval-set.xlsx` | 17 scenarios with expected and actual results |
| `evals/test-log.md` | Results, failures and fixes, model comparison |
| `evals/voice-test-scripts.md` | Scripts for the voice tests |

## Setup
Speech to text and voice: Sarvam. Language model: Gemini 3.5 Flash.

Copy `.env.example` to `.env` and fill it in. `build.py` reads the class key from the assignment PDF each time and never saves it. Set `ASSIGNMENT_PDF` to the PDF's path.

    python3 build.py check
    python3 build.py api
    python3 build.py push

## Results and limits
- 16 of 17 scenarios pass in text chat. The slow-tool case cannot be seen in chat.
- 10 of 17 pass by voice, over five real calls. The other 7 are not tested by voice. Real cost was 11.0 US cents a minute.
- The handoff currently says the line and ends the call. Set `human_handoff.mode` to `transfer` in `agent/agent.json` for a live transfer.
- The model follows the read-back, yes and ownership rules. The API does not enforce them.
