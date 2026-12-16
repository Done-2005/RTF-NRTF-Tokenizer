# Phase 8 Training Report

Two real tiny decoder-only Transformer models were trained with identical hyperparameters, differing only by tokenizer/vocab.
Architecture: 2 layers, d_model 64, 4 heads, FFN 128, max_len 64, Adam lr 3e-3, batch 32, epochs 15, CPU, deterministic seed 20261203.
This is a bounded synthetic sanity check, not an LM quality benchmark.
## NRTF AWW clean-room
- vocab size: 597
- final train loss: 0.929668
- best/final val loss: 2.215959 / 2.845695
- test loss/token acc/perplexity: 2.806898 / 0.390654 / 16.558468
- checkpoint reload ok: True (reloaded `<workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\training\aww\final_checkpoint.pt`)
- test after reload: loss=2.806898, acc=0.390654
- training seconds / tokens/sec: 13.320 / 5268.04
- mean inference latency: 0.002463s
- unknown token rates train/val/test: 0.000000 / 0.106719 / 0.114019
## RTF frozen atoms
- vocab size: 457
- final train loss: 0.655632
- best/final val loss: 0.919585 / 0.943652
- test loss/token acc/perplexity: 0.900634 / 0.758406 / 2.461163
- checkpoint reload ok: True (reloaded `<workspace>/NRTF_AWW_CLEANROOM_IMPLEMENTATION_001/evidence\phase8\training\rtf\final_checkpoint.pt`)
- test after reload: loss=0.900634, acc=0.758406
- training seconds / tokens/sec: 11.625 / 16506.21
- mean inference latency: 0.006574s
- unknown token rates train/val/test: 0.000000 / 0.034075 / 0.028020
