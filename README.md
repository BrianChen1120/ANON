<p align="center"><img src="assets/icon_128.png" width="88" alt="ANON"></p>

<h1 align="center">ANON: Asymmetric and Narrated Outward-expansion Network<br>for Photo Composition Repair</h1>

<p align="center">
Kuan-Lin Chen<sup>1</sup> · Yuan-Kang Lee<sup>2</sup> · Chia-Che Chang<sup>2</sup> · Chih-Heng Chang<sup>1</sup> · Yu-Lun Liu<sup>3</sup><br>
<sup>1</sup>National Taiwan University · <sup>2</sup>MediaTek Inc. · <sup>3</sup>National Yang Ming Chiao Tung University
</p>

<p align="center">
<a href="https://arxiv.org/abs/2611.37640"><img src="https://img.shields.io/badge/arXiv-2611.37640-b31b1b.svg" alt="arXiv"></a>
<a href="https://brianchen1120.github.io/project/anon/"><img src="https://img.shields.io/badge/Project-Page-c9689a.svg" alt="Project page"></a>
<a href="https://huggingface.co/BrianChen54923/ANON"><img src="https://img.shields.io/badge/%F0%9F%A4%97-Model-yellow.svg" alt="Model"></a>
</p>

<!-- VIDEO_DEMO -->

https://github.com/user-attachments/assets/279e581f-84fd-400e-bdb7-d8463ac96075



ANON reads a badly framed photo and outputs how far to expand each side (%) plus a short rationale; any outpainter then fills the new canvas.

![teaser](assets/teaser.jpg)

## Run

Linux with an NVIDIA GPU; inference peaks at about 9.5 GB of GPU memory (tested on an RTX 5080).

```bash
git clone https://github.com/BrianChen1120/ANON.git && cd ANON
bash scripts/setup_env.sh        # conda env "anon" with pinned versions
bash run_demo.sh                 # downloads Qwen3.5-4B + the ANON adapter, runs examples/, checks the outputs
```

Your own photos:

```bash
conda activate anon
python -m anon.infer --images photo.jpg some_folder/ --out outputs/preds.jsonl --canvas-dir outputs/canvas
```

```json
{"composition": "DIA", "subject": "center right", "reason": "To add space on the bottom and left gives the cat room ...",
 "expansion": {"top": 1, "right": 1, "bottom": 39, "left": 39}}
```

`top`/`bottom` are % of the image height, `left`/`right` % of the width. `--canvas-dir` writes `<name>_canvas.png` and `<name>_mask.png` (white = area to fill) for any outpainter.

The code uses the paper's exact prompt (`anon/prompt.py`) and decoding settings; on the paper's 300 test crops it reproduces the reported predictions exactly.
Training code and data-processing scripts will be released later.

## Why ANON?

<!-- VIDEO_WHY -->
https://github.com/user-attachments/assets/598576e4-4df2-45c5-a34e-7810830ae833



## License

Apache-2.0. Built on [Qwen3.5-4B](https://huggingface.co/Qwen/Qwen3.5-4B) and [ms-swift](https://github.com/modelscope/ms-swift). Example photos were taken by the authors.
