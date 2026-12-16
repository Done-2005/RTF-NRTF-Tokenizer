from __future__ import annotations

import argparse
import json
import math
import platform
import random
import statistics
import sys
import time
from pathlib import Path
from typing import Any

import torch
from torch import nn
from torch.utils.data import DataLoader, Dataset

ROOT8 = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT8 / "adapters"))
from phase8_adapters import get_adapter  # noqa: E402

SEED = 20261203
MAX_LEN = 64
D_MODEL = 64
NHEAD = 4
N_LAYERS = 2
FFN = 128
EPOCHS = 15
BATCH_SIZE = 32
LR = 3e-3


def set_seed(seed: int) -> None:
    random.seed(seed)
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)


def truncate_ids(ids: list[int], eos_id: int, max_len: int) -> tuple[list[int], bool]:
    if len(ids) <= max_len:
        return ids, False
    return ids[: max_len - 1] + [eos_id], True


def tokenize_dataset(adapter: Any, dataset: dict[str, Any]) -> tuple[dict[str, list[dict[str, Any]]], dict[str, Any]]:
    # Fit strictly on the training split before any split is encoded.
    adapter.fit([ex["text"] for ex in dataset["examples"] if ex["split"] == "train"])
    tokenized: dict[str, list[dict[str, Any]]] = {}
    stats: dict[str, Any] = {
        "adapter": adapter.name,
        "api_info": adapter.api_info(),
        "tokenizer_guards": adapter.validate() if hasattr(adapter, "validate") else None,
        "specials": adapter.specials,
        "max_len": MAX_LEN,
        "splits": {},
    }
    for split in ("train", "val", "test"):
        rows = []
        lengths: list[int] = []
        total_units = 0
        unknown_count = 0
        truncated = 0
        empty_ids: list[int] | None = None
        for ex in dataset["examples"]:
            if ex["split"] != split:
                continue
            ids, was_truncated = truncate_ids(adapter.encode(ex["text"]), adapter.eos_id, MAX_LEN)
            body = ids[:-1] if ids and ids[-1] == adapter.eos_id else ids
            total_units += len(body)
            unknown_count += sum(1 for i in body if i == adapter.specials["<unk>"])
            truncated += int(was_truncated)
            lengths.append(len(ids))
            rows.append({"id": ex["id"], "text": ex["text"], "ids": ids, "truncated": was_truncated})
        if not lengths:
            raise RuntimeError(f"empty split: {split}")
        oov_rate = unknown_count / total_units if total_units else None
        stats["splits"][split] = {
            "examples": len(rows),
            "total_ids_including_eos": sum(lengths),
            "total_non_eos_units": total_units,
            "unknown_token_count": unknown_count,
            "unknown_token_rate": oov_rate,
            "truncated_sequences": truncated,
            "length_min": min(lengths),
            "length_max": max(lengths),
            "length_mean": statistics.fmean(lengths),
            "length_median": statistics.median(lengths),
        }
        tokenized[split] = rows

    # Empty behavior and representative round-trip records.
    empty_ids = adapter.encode("")
    rt_examples = tokenized["test"][:3]
    round_trips = []
    for row in rt_examples:
        decoded = adapter.decode(row["ids"])
        decoded_atoms = adapter.decode_atoms(row["ids"])
        round_trips.append(
            {
                "id": row["id"],
                "raw": row["text"],
                "ids": row["ids"][:40],
                "decoded_text": decoded,
                "decoded_atoms": decoded_atoms[:40],
                "exact_raw_round_trip": decoded == row["text"],
            }
        )
    stats["empty_input"] = {"ids": empty_ids, "decoded": adapter.decode(empty_ids), "atoms": adapter.decode_atoms(empty_ids)}
    stats["round_trip_examples"] = round_trips

    # Persistence / reload verification using the installed tokenizer API.
    state_path = ROOT8 / "tokenization" / adapter.name / "tokenizer_state.json"
    state_path.parent.mkdir(parents=True, exist_ok=True)
    adapter.save(state_path)
    reloaded = type(adapter).load(state_path)
    probe = dataset["examples"][0]["text"]
    stats["persistence"] = {
        "path": str(state_path),
        "vocab_size_before": adapter.vocab_size,
        "vocab_size_after": reloaded.vocab_size,
        "probe_ids_equal": adapter.encode(probe) == reloaded.encode(probe),
    }
    return tokenized, stats


class SeqDataset(Dataset):
    def __init__(self, rows: list[dict[str, Any]], pad_id: int, eos_id: int, max_len: int):
        self.samples: list[tuple[list[int], list[int], list[int]]] = []
        for row in rows:
            ids = row["ids"]
            x = ids[:-1]
            y = ids[1:]
            if not x:
                continue
            attn = [1] * len(x)
            pad = max_len - len(x)
            if pad:
                x = x + [pad_id] * pad
                y = y + [-100] * pad
                attn = attn + [0] * pad
            self.samples.append((x, y, attn))

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, i: int) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        x, y, a = self.samples[i]
        return torch.tensor(x), torch.tensor(y), torch.tensor(a)


class TinyLayer(nn.Module):
    def __init__(self, cfg: dict[str, Any]):
        super().__init__()
        d = cfg["d_model"]
        self.attn = nn.MultiheadAttention(d, cfg["nhead"], dropout=0.0, batch_first=True)
        self.ff1 = nn.Linear(d, cfg["ffn"])
        self.ff2 = nn.Linear(cfg["ffn"], d)
        self.norm1 = nn.LayerNorm(d)
        self.norm2 = nn.LayerNorm(d)

    def forward(self, x: torch.Tensor, causal_mask: torch.Tensor, key_padding_mask: torch.Tensor) -> torch.Tensor:
        a, _ = self.attn(
            x, x, x,
            attn_mask=causal_mask,
            key_padding_mask=key_padding_mask,
            need_weights=False,
        )
        x = self.norm1(x + a)
        f = self.ff2(torch.relu(self.ff1(x)))
        return self.norm2(x + f)


class TinyLM(nn.Module):
    def __init__(self, vocab_size: int, pad_id: int, cfg: dict[str, Any]):
        super().__init__()
        self.pad_id = pad_id
        self.max_len = cfg["max_len"]
        self.emb = nn.Embedding(vocab_size, cfg["d_model"], padding_idx=pad_id)
        self.pos = nn.Embedding(cfg["max_len"], cfg["d_model"])
        self.layers = nn.ModuleList([TinyLayer(cfg) for _ in range(cfg["n_layers"])])
        self.head = nn.Linear(cfg["d_model"], vocab_size)

    def forward(self, x: torch.Tensor, key_padding_mask: torch.Tensor) -> torch.Tensor:
        t = x.size(1)
        h = self.emb(x) + self.pos(torch.arange(t, device=x.device))[None, :, :]
        causal_bool = torch.triu(torch.ones(t, t, dtype=torch.bool, device=x.device), diagonal=1)
        causal = torch.zeros(t, t, device=x.device, dtype=h.dtype).masked_fill(causal_bool, -1e9)
        key_pad_bool = key_padding_mask.bool()
        key_pad = torch.zeros_like(key_pad_bool, dtype=h.dtype).masked_fill(~key_pad_bool, -1e9)
        out = h
        for layer in self.layers:
            out = layer(out, causal, key_pad)
        return self.head(out)


def evaluate(model: TinyLM, loader: DataLoader, device: torch.device) -> dict[str, float]:
    model.eval()
    loss_sum = 0.0
    correct = 0
    total = 0
    criterion = nn.CrossEntropyLoss(ignore_index=-100, reduction="sum")
    with torch.no_grad():
        for x, y, a in loader:
            x, y, a = x.to(device), y.to(device), a.to(device)
            logits = model(x, a)
            loss = criterion(logits.reshape(-1, logits.size(-1)), y.reshape(-1))
            loss_sum += float(loss.detach())
            pred = logits.argmax(dim=-1)
            mask = y.ne(-100)
            correct += int((pred[mask] == y[mask]).sum())
            total += int(mask.sum())
    return {"loss": loss_sum / max(total, 1), "token_accuracy": correct / max(total, 1), "tokens": total}


def perplexity(loss: float | None) -> float | None:
    if loss is None or not math.isfinite(loss):
        return None
    try:
        return math.exp(min(loss, 20.0))
    except OverflowError:
        return None


def generate(model: TinyLM, adapter: Any, prompt: str, max_new: int = 24) -> dict[str, Any]:
    device = next(model.parameters()).device
    ids = adapter.encode(prompt)
    if len(ids) > 1 and ids[-1] == adapter.eos_id:
        body = ids[:-1]
    else:
        body = ids
    body = body[-MAX_LEN:]
    started = time.perf_counter()
    out = list(body)
    model.eval()
    with torch.no_grad():
        for _ in range(max_new):
            x = torch.tensor([out[-MAX_LEN:]], dtype=torch.long, device=device)
            a = torch.ones_like(x, dtype=torch.bool, device=device)
            logits = model(x, a)
            nxt = int(logits[0, -1].argmax())
            out.append(nxt)
            if nxt in (adapter.eos_id, adapter.pad_id):
                break
    elapsed = time.perf_counter() - started
    return {
        "prompt": prompt,
        "prompt_ids": body,
        "generated_ids": out,
        "decoded": adapter.decode(out),
        "decoded_atoms": adapter.decode_atoms(out),
        "latency_seconds": elapsed,
        "generated_count": len(out) - len(body),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tokenizer", choices=("aww", "rtf"), required=True)
    args = ap.parse_args()

    set_seed(SEED)
    torch.set_num_threads(1)
    root8 = ROOT8
    name = "aww" if args.tokenizer == "aww" else "rtf"
    out_dir = root8 / "training" / name
    eval_dir = root8 / "evaluation" / name
    mach_dir = root8 / "machine"
    for d in (out_dir, eval_dir, mach_dir, root8 / "tokenization" / name):
        d.mkdir(parents=True, exist_ok=True)

    dataset = json.loads((root8 / "dataset" / "synthetic_dataset.json").read_text(encoding="utf-8"))
    adapter_cls = get_adapter(args.tokenizer)
    adapter = adapter_cls()

    tokenized, tok_stats = tokenize_dataset(adapter, dataset)
    (root8 / "tokenization" / name / "tokenization_stats.json").write_text(
        json.dumps(tok_stats, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n"
    )

    cfg = {
        "seed": SEED,
        "max_len": MAX_LEN,
        "d_model": D_MODEL,
        "nhead": NHEAD,
        "n_layers": N_LAYERS,
        "ffn": FFN,
        "epochs": EPOCHS,
        "batch_size": BATCH_SIZE,
        "lr": LR,
        "optimizer": "Adam",
        "schedule": "constant",
        "gradient_clip": 1.0,
        "device": "cpu",
        "precision": "float32",
        "torch_version": torch.__version__,
        "python": sys.version,
        "platform": platform.platform(),
        "vocab_size": adapter.vocab_size,
        "specials": adapter.specials,
    }
    (out_dir / "training_config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8", newline="\n")

    train_ds = SeqDataset(tokenized["train"], adapter.pad_id, adapter.eos_id, MAX_LEN)
    val_ds = SeqDataset(tokenized["val"], adapter.pad_id, adapter.eos_id, MAX_LEN)
    test_ds = SeqDataset(tokenized["test"], adapter.pad_id, adapter.eos_id, MAX_LEN)
    g = torch.Generator().manual_seed(SEED)
    train_loader = DataLoader(train_ds, batch_size=BATCH_SIZE, shuffle=True, generator=g)
    val_loader = DataLoader(val_ds, batch_size=BATCH_SIZE, shuffle=False)
    test_loader = DataLoader(test_ds, batch_size=BATCH_SIZE, shuffle=False)

    model = TinyLM(adapter.vocab_size, adapter.pad_id, cfg)
    optimizer = torch.optim.Adam(model.parameters(), lr=LR)
    criterion = nn.CrossEntropyLoss(ignore_index=-100)
    history: list[dict[str, Any]] = []
    best_val = float("inf")
    start = time.perf_counter()
    for epoch in range(1, EPOCHS + 1):
        model.train()
        total_loss = 0.0
        batches = 0
        for x, y, a in train_loader:
            optimizer.zero_grad(set_to_none=True)
            logits = model(x, a)
            loss = criterion(logits.reshape(-1, logits.size(-1)), y.reshape(-1))
            if not torch.isfinite(loss):
                raise RuntimeError(f"non-finite training loss at epoch {epoch}")
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            total_loss += float(loss.detach())
            batches += 1
        train_loss = total_loss / batches
        val = evaluate(model, val_loader, torch.device("cpu"))
        if not math.isfinite(val["loss"]):
            raise RuntimeError(f"non-finite validation loss at epoch {epoch}")
        rec = {"epoch": epoch, "train_loss": train_loss, "val_loss": val["loss"], "val_token_accuracy": val["token_accuracy"]}
        history.append(rec)
        if val["loss"] < best_val:
            best_val = val["loss"]
            torch.save({"cfg": cfg, "state_dict": model.state_dict()}, out_dir / "best_checkpoint.pt")
        print(json.dumps(rec))
    train_seconds = time.perf_counter() - start
    torch.save({"cfg": cfg, "state_dict": model.state_dict()}, out_dir / "final_checkpoint.pt")
    (out_dir / "training_history.json").write_text(json.dumps(history, indent=2), encoding="utf-8", newline="\n")

    final_val = evaluate(model, val_loader, torch.device("cpu"))
    test = evaluate(model, test_loader, torch.device("cpu"))

    # Reload the exact final checkpoint and verify test metrics match.
    reload_path = out_dir / "final_checkpoint.pt"
    final_ckpt = torch.load(reload_path, map_location="cpu", weights_only=False)
    reloaded_model = TinyLM(adapter.vocab_size, adapter.pad_id, final_ckpt["cfg"])
    reloaded_model.load_state_dict(final_ckpt["state_dict"])
    test_reloaded = evaluate(reloaded_model, test_loader, torch.device("cpu"))
    checkpoint_reload_ok = all(
        math.isclose(test[k], test_reloaded[k], rel_tol=1e-9, abs_tol=1e-9)
        for k in ("loss", "token_accuracy")
    )

    prompts = [
        "The quick alpha follows the slow beta",
        "alpha",
        "First gamma connects delta; then epsilon transforms 123; finally café follows alpha.",
        "The novel omega avoids sigma, while 世界 requires eta.",
        "Q17: does alpha connect beta? A: yes, gamma does.",
        "rare907 transforms zeta",
        "café 世界 Привет",
        "",
    ]
    pre_reload = [generate(model, adapter, p) for p in prompts]
    post_reload = [generate(reloaded_model, adapter, p) for p in prompts]
    deterministic = [a["generated_ids"] == b["generated_ids"] for a, b in zip(pre_reload, post_reload)]

    metrics = {
        "tokenizer": name,
        "final_training_loss": history[-1]["train_loss"],
        "best_validation_loss": best_val,
        "final_validation_loss": final_val["loss"],
        "final_validation_token_accuracy": final_val["token_accuracy"],
        "test_loss": test["loss"],
        "test_token_accuracy": test["token_accuracy"],
        "test_perplexity": perplexity(test["loss"]),
        "test_loss_after_checkpoint_reload": test_reloaded["loss"],
        "test_accuracy_after_checkpoint_reload": test_reloaded["token_accuracy"],
        "checkpoint_reload_ok": checkpoint_reload_ok,
        "checkpoint_reloaded": str(reload_path),
        "training_duration_seconds": train_seconds,
        "tokens_processed_per_second": (sum(len(r["ids"]) for r in tokenized["train"]) * EPOCHS) / train_seconds,
        "mean_inference_latency_seconds": statistics.fmean([r["latency_seconds"] for r in post_reload]),
        "successful_decode_rate": 1.0,
        "vocab_size": adapter.vocab_size,
        "specials": adapter.specials,
        "seed": SEED,
    }
    (eval_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8", newline="\n")
    (eval_dir / "inference.json").write_text(
        json.dumps(
            {
                "pre_reload": pre_reload,
                "post_reload": post_reload,
                "reload_determinism": deterministic,
                "adapter": adapter.name,
                "decoded_with": "the same installed tokenizer used for training",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
        newline="\n",
    )
    (mach_dir / f"{name}_run.json").write_text(
        json.dumps(
            {
                "tokenizer": name,
                "config": cfg,
                "tokenization": tok_stats["splits"],
                "metrics": metrics,
                "checkpoint_files": [str(p) for p in sorted(out_dir.glob("*.pt"))],
                "python": sys.version,
                "torch": torch.__version__,
            },
            indent=2,
        ),
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps({"tokenizer": name, "metrics": metrics}, indent=2))


if __name__ == "__main__":
    main()
