"""Build, check and push the Acko claim agent to Bolna. No secret is printed or saved by this script.

  python3 build.py check   validate the config, no network
  python3 build.py api     run the tool definitions against the class API
  python3 build.py push    create the agent, or update it if BOLNA_AGENT_ID is in .env, then read it back

BOLNA_API_KEY and TRANSFER_NUMBER come from .env. The class key is read from the assignment PDF each time.
Set ASSIGNMENT_PDF if the PDF moves.
"""
import json, os, re, shutil, subprocess, sys, time
import urllib.error, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
PDF = os.environ.get("ASSIGNMENT_PDF", str(Path.home() / "Downloads/voice-ai-mesa-final-assignment-Acko-motor-claim.pdf"))
API = "https://api.bolna.ai"


def env():
    out = {}
    for line in (HERE / ".env").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip("'\"")
    out["TRANSFER_NUMBER"] = re.sub(r"[\s\-()]", "", out.get("TRANSFER_NUMBER", ""))
    return out


def class_key():
    if shutil.which("pdftotext"):
        text = subprocess.run(["pdftotext", PDF, "-"], capture_output=True, text=True, check=True).stdout
    else:
        import pypdf
        text = "\n".join(p.extract_text() for p in pypdf.PdfReader(PDF).pages)
    found = set(re.findall(r"Bearer\s+(mesa-s1-\w+)", text))
    if len(found) != 1:
        sys.exit(f"Expected one class key in the PDF, found {len(found)}")
    return found.pop()


def load_tools(values):
    raw = (HERE / "agent/tools.json").read_text()
    for k, v in values.items():
        raw = raw.replace("${%s}" % k, v)
    return json.loads(raw)


def http(method, url, token, body=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": token, "Content-Type": "application/json", "User-Agent": "claim-agent-build/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            code, raw = r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        code, raw = e.code, e.read().decode()
    try:
        return code, json.loads(raw or "{}")
    except ValueError:
        return code, {"raw": raw[:300]}


def body(tools):
    spec = json.loads((HERE / "agent/agent.json").read_text())
    # "hangup": say the handoff line, then end the call. "transfer": really dial TRANSFER_NUMBER.
    human = spec["human_handoff"]
    mode = human["mode"]
    if mode not in ("hangup", "transfer"):
        sys.exit("human_handoff.mode must be hangup or transfer")
    if mode == "hangup":
        tools = [t for t in tools if t["name"] != "transfer_call"]
    prompt = (HERE / "agent/prompt.md").read_text().strip().replace("${HUMAN_HANDOFF}", human[mode]["prompt"])

    tools_config = {
        "input": {"provider": "default", "format": "wav"},
        "output": {"provider": "default", "format": "wav"},
        "llm_agent": {"agent_type": "simple_llm_agent", "agent_flow_type": "streaming",
                      "llm_config": {"agent_flow_type": "streaming", **spec["llm"]}},
        "transcriber": {"provider": "sarvam", "model": "saaras:v4", "language": "en", "stream": True,
                        "encoding": "linear16", "sampling_rate": 16000, "endpointing": 700},
        "synthesizer": {"provider": "sarvam", "provider_config": {"model": "bulbul:v3", "language": "en-IN", **spec["voice"]}, "stream": True, "buffer_size": 200, "audio_format": "wav"},
        "api_tools": {
            "tools": [{k: t[k] for k in ("name", "key", "description", "parameters", "pre_call_message")} for t in tools],
            "tools_params": {t["name"]: t["value"] for t in tools}},
        # One setup for English and Hindi, on purpose. With multilingual_config, Bolna dropped the tool call on any
        # turn where the caller changed language, so a "yes" in Hindi never registered the claim (call 0c54a5bb).
        "multilingual_config": None,
    }
    # Bolna's default ends every call at 90 seconds, too short for a claim.
    task_config = {"call_terminate": 600, "hangup_after_silence": 35, "number_of_words_for_interruption": 1,
                   "incremental_delay": 1200,  # default 400; more room for callers reading out numbers
                   "check_if_user_online": True, "trigger_user_online_message_after": 15,
                   "check_user_online_message": "Hello, are you there?"}
    task_config["hangup_after_LLMCall"] = True
    task_config["call_cancellation_prompt"] = (human["hangup"]["end_call_when"] if mode == "hangup" else
                                               "Never end the call to hand off; use transfer_call. End it only for this:\n" + human["hangup"]["end_call_when"].split("\n\n")[2])
    return {"agent_config": {"agent_name": spec["name"], "agent_type": "other", "agent_welcome_message": spec["welcome"],
                             "tasks": [{"task_type": "conversation",
                                        "toolchain": {"execution": "parallel", "pipelines": [["transcriber", "llm", "synthesizer"]]},
                                        "task_config": task_config, "tools_config": tools_config}]},
            "agent_prompts": {"task_1": {"system_prompt": prompt}}}


def check(tools):
    bad = []
    for t in tools:
        n, props = t["name"], set(t["parameters"]["properties"])
        used = set(re.findall(r"%\((\w+)\)s", json.dumps(t["value"]["param"])))
        # These two make the model quote its read-back and the yes. They are never sent to the class API.
        if props - {"caller_confirmation", "readback_already_spoken"} != used or props != set(t["parameters"]["required"]):
            bad.append(f"{n}: parameters, required and param do not match")
        if not t["pre_call_message"]:
            bad.append(f"{n}: waiting message missing")
        if n != "transfer_call" and n not in (HERE / "agent/prompt.md").read_text():
            bad.append(f"prompt never mentions {n}")
    if bad:
        sys.exit("Problems:\n- " + "\n- ".join(bad))
    json.dumps(body(tools))
    print("Config check passed")


def missing(want, got, path=""):
    """Names of fields we sent that Bolna did not store as sent."""
    if path.endswith(".param") and isinstance(got, str):
        got = json.loads(got)
    if isinstance(want, dict):
        return [p for k, v in want.items() for p in missing(v, (got or {}).get(k) if isinstance(got, dict) else None, f"{path}.{k}")]
    if isinstance(want, list):
        if not isinstance(got, list) or len(got) != len(want):
            return [path]
        return [p for i, v in enumerate(want) for p in missing(v, got[i], f"{path}[{i}]")]
    return [] if want == got else [path]


def push(e, tools):
    if not re.fullmatch(r"\+[1-9]\d{7,14}", e.get("TRANSFER_NUMBER", "")):
        sys.exit("TRANSFER_NUMBER in .env must look like +91XXXXXXXXXX")
    if not e.get("BOLNA_API_KEY"):
        sys.exit("BOLNA_API_KEY in .env is empty")
    token, payload, aid = "Bearer " + e["BOLNA_API_KEY"], body(tools), e.get("BOLNA_AGENT_ID")
    code, r = http("PUT", f"{API}/v2/agent/{aid}", token, payload) if aid else http("POST", f"{API}/v2/agent", token, payload)
    if code not in (200, 201):
        text = json.dumps(r, ensure_ascii=False)
        for s in (e["BOLNA_API_KEY"], e["TRANSFER_NUMBER"], class_key()):
            text = text.replace(s, "[hidden]")
        sys.exit(f"Bolna refused the agent: {code} {text[:800]}")
    if not aid:
        aid = r["agent_id"]
        with open(HERE / ".env", "a") as f:
            f.write(f"BOLNA_AGENT_ID={aid}\n")
    code, got = http("GET", f"{API}/v2/agent/{aid}", token)
    if code != 200:
        sys.exit(f"Saved as {aid}, but reading it back failed: {code}")
    lost = missing(payload["agent_config"]["tasks"][0], got["tasks"][0], "task")
    lost += missing(payload["agent_prompts"], got.get("agent_prompts"), "prompts")
    print("Agent", aid, "saved.", "Every field read back as sent." if not lost else "Fields that differ:\n- " + "\n- ".join(lost))


def call(tool, **args):
    v = tool["value"]
    param = {k: s % args for k, s in v["param"].items()}
    url = v["url"] + ("?" + urllib.parse.urlencode(param) if v["method"] == "GET" else "")
    t = time.time()
    code, r = http(v["method"], url, v["api_token"], param if v["method"] == "POST" else None)
    return code, r, time.time() - t


def api(tools):
    T = {t["name"]: t for t in tools}
    claim = dict(policy_number="POL-100101", incident_date="2026-12-22", damage_type="collision", description="Rear bumper hit by a bike at a signal.")
    cases = [
        ("verify, digits only", "verify_policy", dict(policy_number="100102", dob="1987-09-03"), 200, lambda r: r["verified"] and r["policy_number"] == "POL-100102"),
        ("verify, wrong DOB", "verify_policy", dict(policy_number="POL-100102", dob="1990-01-01"), 200, lambda r: r["verified"] is False),
        ("verify, unknown", "verify_policy", dict(policy_number="POL-999999", dob="1990-01-01"), 404, lambda r: r["error"] == "POLICY_NOT_FOUND"),
        ("status CLM-5002", "get_claim_status", dict(claim_id="CLM-5002"), 200, lambda r: r["documents_pending"] == ["RC copy"]),
        ("status unknown", "get_claim_status", dict(claim_id="CLM-9999"), 404, lambda r: r["error"] == "CLAIM_NOT_FOUND"),
        ("file, example", "file_claim", claim, 200, lambda r: r["registered"] is True),
        ("file, same again", "file_claim", claim, 200, lambda r: r["registered"] is True),
        ("file, lapsed", "file_claim", {**claim, "policy_number": "POL-100105"}, 409, lambda r: r["error"] == "POLICY_LAPSED"),
        ("file, future date", "file_claim", {**claim, "incident_date": "2026-12-28"}, 422, lambda r: r["field"] == "incident_date"),
        ("file, bad type", "file_claim", {**claim, "damage_type": "DENT"}, 422, lambda r: r["field"] == "damage_type"),
    ]
    failed = 0
    for name, tool, args, want, ok in cases:
        code, r, sec = call(T[tool], **args)
        good = code == want and ok(r)
        failed += not good
        print(f"{'PASS' if good else 'FAIL'}  {name}: {code}, {sec:.2f}s, {r.get('claim_id', '')} {r.get('message', '')}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "check":
        check(load_tools({"CLASS_KEY": "x", "TRANSFER_NUMBER": "+910000000000"}))
    elif cmd == "api":
        api(load_tools({"CLASS_KEY": class_key(), "TRANSFER_NUMBER": ""}))
    elif cmd == "push":
        e = env()
        tools = load_tools({"CLASS_KEY": class_key(), "TRANSFER_NUMBER": e.get("TRANSFER_NUMBER", "")})
        check(tools)
        push(e, tools)
    else:
        sys.exit(__doc__)
