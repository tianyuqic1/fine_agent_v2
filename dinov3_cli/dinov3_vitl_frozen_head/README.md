# DINOv3 ViT-L Frozen Backbone + Classification Head

独立流程：冻结 DINOv3 ViT-L 主干，先提取特征，再训练线性分类头。  
目录内代码不依赖仓库其他模块，方便你后续与 agent 融合。

## 1) 安装依赖

```bash
pip install torch torchvision tqdm pillow
```

> 首次运行会通过 `torch.hub` 下载 DINOv3 权重与代码，需联网。

## 2) 数据组织

使用 `ImageFolder` 结构：

```text
your_dataset_root/
  train/
    class_a/*.jpg
    class_b/*.jpg
  val/
    class_a/*.jpg
    class_b/*.jpg
```

## 3) 提取冻结特征

```bash
python dinov3_vitl_frozen_head/extract_features.py \
  --data_root /path/to/your_dataset_root \
  --cache_out dinov3_vitl_frozen_head/cache.pt \
  --device cuda \
  --batch_size 32 \
  --num_workers 8 \
  --repo facebookresearch/dinov3 \
  --model_name dinov3_vitl16 \
  --image_size 518
```

## 4) 训练分类头

```bash
python dinov3_vitl_frozen_head/train_head.py \
  --cache_path dinov3_vitl_frozen_head/cache.pt \
  --output_dir outputs/dinov3_vitl_frozen_head \
  --epochs 80 \
  --batch_size 512 \
  --optimizer adamw \
  --lr 1e-3 \
  --weight_decay 5e-4 \
  --device cuda
```

输出：
- `best_model.pth`: 冻结主干 + 最优分类头权重。

## 5) 单张图推理

```bash
python dinov3_vitl_frozen_head/infer.py \
  --ckpt outputs/dinov3_vitl_frozen_head/best_model.pth \
  --image /path/to/test.jpg \
  --device cuda
```

## 6) 多图批量推理（导出 CSV）

```bash
python dinov3_vitl_frozen_head/infer_batch.py \
  --ckpt outputs/dinov3_vitl_frozen_head/best_model.pth \
  --input_dir /path/to/images_or_folder \
  --output_csv outputs/dinov3_vitl_frozen_head/preds.csv \
  --device cuda \
  --recursive \
  --topk 3
```

常用参数：
- `--recursive`：递归扫描子目录中的图片。
- `--extensions`：自定义扩展名（默认 `.jpg,.jpeg,.png,.bmp,.webp`）。
- `--topk`：每张图导出前 k 个预测类别及概率。

## 说明

- 你可以通过 `--repo` 和 `--model_name` 切换到其他 DINOv3 变体。
- 若你环境中 DINOv3 的 hub 名称与 `dinov3_vitl16` 不一致，改 `--model_name` 即可。
