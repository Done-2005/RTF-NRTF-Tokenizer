import json
import sys
from pathlib import Path

import torch

r = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(r / "scripts"))
sys.path.insert(0, str(r / "adapters"))
import phase8_workflow as w
from phase8_adapters import AwwAdapter

w.set_seed(20261203)
d = json.loads((r / "dataset" / "synthetic_dataset.json").read_text(encoding="utf-8"))
a = AwwAdapter()
tok, stats = w.tokenize_dataset(a, d)
ds = w.SeqDataset(tok["val"], a.pad_id, a.eos_id, w.MAX_LEN)
x, y, attn = ds[0]
print("x", x[:20].tolist())
print("y", y[:20].tolist())
print("attn", attn[:20].tolist())
cfg = json.loads((r / "training" / "aww" / "training_config.json").read_text(encoding="utf-8"))
m = w.TinyLM(a.vocab_size, a.pad_id, cfg)
m.eval()
with torch.no_grad():
    logits = m(x[None, :], attn[None, :])
    print("logits_finite", bool(torch.isfinite(logits).all()), "abs_max", float(logits.abs().max()))
    loss = torch.nn.functional.cross_entropy(
        logits.reshape(-1, logits.size(-1)), y.reshape(-1), ignore_index=-100
    )
    print("loss", float(loss))
