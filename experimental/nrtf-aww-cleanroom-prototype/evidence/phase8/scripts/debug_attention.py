import torch

d, heads, t, b = 64, 4, 8, 2
attn = torch.nn.MultiheadAttention(d, heads, batch_first=True, dropout=0.0)
h = torch.randn(b, t, d)
causal_bool = torch.triu(torch.ones(t, t, dtype=torch.bool), diagonal=1)
causal_float = torch.zeros(t, t).masked_fill(causal_bool, -1e9)
km_bool = torch.tensor([[1] * 5 + [0] * 3, [1] * 8], dtype=torch.bool)
km_float = torch.zeros(b, t).masked_fill(~km_bool, -1e9)
for label, mask, kp in [
    ("float_floatkp", causal_float, km_float),
    ("bool_boolkp", causal_bool, km_bool),
]:
    out, w = attn(h, h, h, attn_mask=mask, key_padding_mask=kp, need_weights=True)
    print(label, bool(torch.isfinite(out).all()), bool(torch.isfinite(w).all()))
