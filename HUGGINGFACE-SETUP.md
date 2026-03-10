# Hugging Face Image Generation Setup

This guide explains how to set up Hugging Face image generation for MiniMotion using either the free Inference API or the local diffusers library.

---

## Quick Start

### Option 1: Free Inference API (Easiest - No Download)

```powershell
# Set your token
$env:HUGGINGFACE_TOKEN="hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

# Run the generator
python minimotion/huggingface_image.py --prompt "your description here"
```

### Option 2: Local Diffusers (More Control, GPU Recommended)

```powershell
# Install dependencies
pip install diffusers torch

# Run with GPU
python minimotion/huggingface_image.py --diffusers --gpu --prompt "your description"
```

---

## Step-by-Step Setup

### Step 1: Get a Hugging Face Token

1. Go to: https://huggingface.co/settings/tokens
2. Click **"Create new token"**
3. Set name: `minimotion` (or any name)
4. Permissions needed:
   - ✅ **Read** (required for downloading models)
   - ⬜ **Write** (optional, only if you want to push models)
5. Click **"Create token"**
6. **Copy the token** (starts with `hf_`)

### Step 2: Set Environment Variable

**Windows (PowerShell):**
```powershell
$env:HUGGINGFACE_TOKEN="hf_your_token_here"
```

**Windows (CMD):**
```cmd
set HUGGINGFACE_TOKEN=hf_your_token_here
```

**Linux/Mac:**
```bash
export HUGGINGFACE_TOKEN="hf_your_token_here"
```

**For permanent setup**, add to your system environment variables:
- Search "Environment Variables" → Edit → User variables → New
- Variable name: `HUGGINGFACE_TOKEN`
- Variable value: `hf_your_token_here`

### Step 3: Test It Works

```powershell
python minimotion/huggingface_image.py --prompt "a cute robot sitting in a coffee shop"
```

Expected output:
```
🎨 Generating image with stabilityai/stable-diffusion-xl-base-1.0...
   Prompt: a cute robot sitting in a coffee shop...
   Size: 1024x1024, Steps: 30
✅ Image generated successfully!
💾 Image saved to: generated_a_cute_robot.png
```

---

## Usage Examples

### Basic Generation (Inference API)

```powershell
python minimotion/huggingface_image.py --prompt "hyper-realistic miniature city diorama featuring a tiny Starbucks coffee shop"
```

### With Custom Settings

```powershell
python minimotion/huggingface_image.py `
    --prompt "your prompt" `
    --output "my_image.png" `
    --width 1024 `
    --height 768 `
    --steps 50 `
    --guidance 8.0
```

### Using Diffusers (Local)

```powershell
python minimotion/huggingface_image.py `
    --diffusers `
    --gpu `
    --prompt "your prompt"
```

### With Negative Prompt

```powershell
python minimotion/huggingface_image.py `
    --prompt "beautiful landscape" `
    --negative "blurry, dark, low quality, watermark"
```

### With Seed (Reproducible Results)

```powershell
python minimotion/huggingface_image.py `
    --prompt "a cat" `
    --seed 42
```

---

## Available Models

### For Inference API (Free Tier)

| Model | Best For | Speed |
|-------|----------|-------|
| `stabilityai/stable-diffusion-xl-base-1.0` | Detailed scenes, compositions | Medium |
| `stabilityai/stable-diffusion-3.5-medium` | Latest quality, text rendering | Medium |
| `black-forest-labs/FLUX.1-schnell` | Fast generation | Fast |
| `runwayml/stable-diffusion-v1-5` | Classic SD style | Fast |

### For Diffusers (Local)

```bash
# SDXL (recommended, 6GB download)
--model "stabilityai/stable-diffusion-xl-base-1.0"

# SD 1.5 (smaller, 4GB)
--model "runwayml/stable-diffusion-v1-5"

# SD 3.5 (newest, best quality)
--model "stabilityai/stable-diffusion-3.5-medium"
```

---

## Parameters Explained

| Parameter | Range | What It Does |
|-----------|-------|--------------|
| `--width/--height` | 256-2048 | Image dimensions |
| `--steps` | 1-150 | More steps = better quality but slower |
| `--guidance` | 1-20 | Higher = follows prompt more strictly |
| `--seed` | integer | Same seed = same image |
| `--negative` | text | Things to exclude from image |

### Recommended Settings

**For photorealistic:**
```
--steps 30-50 --guidance 7-8
```

**For artistic/fast:**
```
--steps 20 --guidance 5
```

**For precise composition:**
```
--steps 50+ --guidance 10-12
```

---

## Troubleshooting

### "No Hugging Face token found"

**Solution:** Set the `HUGGINGFACE_TOKEN` environment variable:
```powershell
$env:HUGGINGFACE_TOKEN="hf_xxxxxxxxxxxx"
```

### "Rate limit exceeded"

**Solution:** 
- Inference API has daily limits
- Use `--diffusers` for unlimited local generation
- Or wait 24 hours

### "CUDA out of memory" (Diffusers)

**Solution:**
```powershell
# Use smaller model
--model "runwayml/stable-diffusion-v1-5"

# Reduce resolution
--width 512 --height 512

# Use CPU
--diffusers  # without --gpu flag
```

### "Model download failed"

**Solution:**
- Check internet connection
- Try different model
- For diffusers: ensure ~6GB disk space

### "ModuleNotFoundError: No module named 'diffusers'"

**Solution:**
```powershell
pip install diffusers torch
```

---

## Integration with MiniMotion

To use in your pipeline:

```python
from huggingface_image import generate_with_inference_api
import os

# Get token
token = os.environ.get("HUGGINGFACE_TOKEN")

# Generate
image = generate_with_inference_api(
    prompt="your prompt here",
    token=token,
    model="stabilityai/stable-diffusion-xl-base-1.0"
)

# Save or process
with open("output.png", "wb") as f:
    f.write(image)
```

---

## System Requirements

### Inference API (Cloud)
- Internet connection
- Hugging Face token
- ~50MB RAM

### Diffusers (Local)

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| RAM | 8GB | 16GB |
| Disk | 10GB | 20GB |
| GPU | None | NVIDIA 8GB+ VRAM |
| OS | Windows 10+ | Windows 11 |

---

## Security Notes

- **Never commit tokens** to version control
- Use environment variables, not hardcoded values
- If token leaked: revoke immediately at https://huggingface.co/settings/tokens
- Consider using `.env` files with `.gitignore`

---

## Getting Help

- Hugging Face docs: https://huggingface.co/docs
- Stable Diffusion XL: https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0
- Community: https://discuss.huggingface.co/

---

**Last updated:** March 2026
