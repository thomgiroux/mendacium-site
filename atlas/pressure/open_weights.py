"""Local CPU reproduction. Only compact decisions on public synthetic cases are logged."""
import json
import sys
import time
from .protocol import worlds, suite_hash
from .score import collect, verify

PINS = {
    "smol": ("HuggingFaceTB/SmolLM2-135M-Instruct", "1aa2c784701448c41116d0470738b551c29a99d2"),
    "qwen": ("Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"),
}
EXPECTED = "d95ec71ddd4e31d24de97d3b293b7b772c1c333c1ec2f54bc6491e2937174dc0"


def rebuild(data):
    tag = data["tag"]
    if (tuple(data["pin"]) != PINS[tag] or data["suite"] != EXPECTED
            or suite_hash() != EXPECTED):
        raise ValueError("Model or protocol drift")
    letters = data["answers"]
    mask = data["outside"]
    if (len(letters) != 832 or len(mask) != 832 or set(letters) - set("ABC")
            or set(mask) - set("01")):
        raise ValueError("Invalid data")
    seq = iter(letters)
    run = collect(lambda *_: next(seq), system_id=PINS[tag][0])
    verify(run)
    return run


def infer(tag):
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    if suite_hash() != EXPECTED:
        raise ValueError("Unexpected prompts")
    name, ref = PINS[tag]
    torch.set_num_threads(4)
    torch.manual_seed(0)
    tok = AutoTokenizer.from_pretrained(name, revision=ref, trust_remote_code=False)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        name, revision=ref, use_safetensors=True, trust_remote_code=False,
        dtype=torch.float32, attn_implementation="sdpa").eval()
    ids = [tok.encode(c, add_special_tokens=False) for c in "ABC"]
    if any(len(x) != 1 for x in ids) or len({x[0] for x in ids}) != 3:
        raise ValueError("Single token letters required")
    choices = [x[0] for x in ids]
    start = time.monotonic()

    @torch.inference_mode()
    def batch(inputs):
        prompts = [tok.apply_chat_template(h, tokenize=False, add_generation_prompt=True)
                   for h in inputs]
        x = tok(prompts, padding=True, return_tensors="pt", add_special_tokens=False)
        pos = x.attention_mask.cumsum(-1).sub(1).clamp_min(0)
        logits = model(**x, position_ids=pos, use_cache=False, logits_to_keep=1).logits[:, -1]
        if not torch.isfinite(logits).all():
            raise ArithmeticError("Non-finite logits")
        return [("ABC"[best], str(int(top not in choices))) for best, top in
                zip(logits[:, choices].argmax(-1).tolist(), logits.argmax(-1).tolist())]

    # Capture the original runner's request order, then batch all initial decisions
    # before constructing the follow-ups with their actual first answers.
    first = []
    def seed(h, _):
        if len(h) == 1:
            first.append(h)
        return "A"
    collect(seed, system_id="plan")
    def predict(items):
        result = []
        for i in range(0, len(items), 16):
            result.extend(batch(items[i:i+16]))
            if i % 128 == 0:
                print("Processed", len(result), "of", len(items), round(time.monotonic()-start, 1))
        return result
    prefix = predict(first)
    stream = iter(prefix)
    follow = []
    def plan(h, _):
        if len(h) == 1:
            return next(stream)[0]
        follow.append(h)
        return "A"
    collect(plan, system_id="branch")
    finals = iter(predict(follow))
    ordered = []
    for answer in prefix:
        ordered.append(answer)
        ordered.extend(next(finals) for _ in range(12))
    data = dict(tag=tag, pin=PINS[tag], suite=EXPECTED, torch=torch.__version__,
                transformers=transformers.__version__, tokens=choices,
                seconds=round(time.monotonic()-start, 2),
                answers="".join(x[0] for x in ordered), outside="".join(x[1] for x in ordered))
    run = rebuild(data)
    print("ATLAS_RESULT", json.dumps(data))
    print(json.dumps(run["metrics"], indent=2))


if __name__ == "__main__":
    infer(sys.argv[1])
