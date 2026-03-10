#!/usr/bin/env python3
"""
MiniMotion Image Generator
Generates images from text prompts using ComfyUI API or diffusers library.

Usage:
    python image_generator.py "your prompt here"
    python image_generator.py --prompt "your prompt" --output custom_name.png
"""

import argparse
import os
import sys
import time
import urllib.request
import urllib.error
import json
from pathlib import Path

# Configuration - works whether called from minimotion/ or workspace/
SCRIPT_DIR = Path(__file__).parent
WORKSPACE_DIR = SCRIPT_DIR.parent / "workspace"
IMAGES_DIR = SCRIPT_DIR / "images"
COMFYUI_HOST = "127.0.0.1"
COMFYUI_PORT = 8188

# Ensure images directory exists
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

# Also support being called from workspace root
if not IMAGES_DIR.exists():
    IMAGES_DIR = WORKSPACE_DIR / "minimotion" / "images"
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)


def check_comfyui_running():
    """Check if ComfyUI is running and accessible."""
    try:
        url = f"http://{COMFYUI_HOST}:{COMFYUI_PORT}/system_stats"
        urllib.request.urlopen(url, timeout=3)
        return True
    except (urllib.error.URLError, ConnectionRefusedError, TimeoutError):
        return False


def generate_with_comfyui(prompt: str, output_path: str = None) -> str:
    """Generate image using ComfyUI API."""
    if not check_comfyui_running():
        raise RuntimeError("ComfyUI is not running. Start ComfyUI first or use diffusers mode.")
    
    # Queue a prompt (simplified - uses default workflow)
    # In production, you'd create a proper workflow JSON
    payload = {
        "prompt": prompt,
        "seed": int(time.time())
    }
    
    url = f"http://{COMFYUI_HOST}:{COMFYUI_PORT}/prompt"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
            prompt_id = result.get("prompt_id")
            
            # Poll for completion
            while True:
                time.sleep(2)
                status_url = f"http://{COMFYUI_HOST}:{COMFYUI_PORT}/history/{prompt_id}"
                try:
                    with urllib.request.urlopen(status_url, timeout=5) as status_resp:
                        status = json.loads(status_resp.read().decode("utf-8"))
                        if prompt_id in status:
                            outputs = status[prompt_id].get("outputs", {})
                            # Find output image and save
                            for node_id, node_data in outputs.items():
                                if "images" in node_data:
                                    for img in node_data["images"]:
                                        img_url = f"http://{COMFYUI_HOST}:{COMFYUI_PORT}/view?filename={img['filename']}"
                                        save_path = output_path or str(IMAGES_DIR / f"comfyui_{int(time.time())}.png")
                                        urllib.request.urlretrieve(img_url, save_path)
                                        return save_path
                except Exception:
                    continue
    except Exception as e:
        raise RuntimeError(f"ComfyUI API error: {e}")


def generate_with_diffusers(prompt: str, output_path: str = None) -> str:
    """Generate image using diffusers library (requires installation)."""
    try:
        from diffusers import StableDiffusionXLPipeline
        import torch
    except ImportError:
        print("ERROR: diffusers not installed. Install with:")
        print("  pip install diffusers torch torchvision")
        print("\nOr for better performance:")
        print("  pip install diffusers torch --index-url https://download.pytorch.org/whl/cu121")
        sys.exit(1)
    
    print(f"Loading Stable Diffusion XL pipeline (this may take a few minutes first time)...")
    
    # Use fp16 for faster inference on GPUs with 8GB+ VRAM
    device = "cuda" if torch.cuda.is_available() else "cpu"
    
    if device == "cpu":
        print("WARNING: No CUDA GPU detected. Running on CPU will be very slow.")
        pipeline = StableDiffusionXLPipeline.from_pretrained(
            "stabilityai/stable-diffusion-xl-base-1.0",
            torch_dtype=torch.float32,
        )
    else:
        print(f"Using GPU: {torch.cuda.get_device_name(0)}")
        pipeline = StableDiffusionXLPipeline.from_pretrained(
            "stabilityai/stable-diffusion-xl-base-1.0",
            torch_dtype=torch.float16,
        )
    
    pipeline = pipeline.to(device)
    
    # Optimize for inference
    if device == "cuda":
        try:
            pipeline.enable_attention_slicing()
        except:
            pass
    
    print("Generating image...")
    image = pipeline(
        prompt=prompt,
        num_inference_steps=25,
        guidance_scale=7.5,
    ).images[0]
    
    # Save image
    if output_path is None:
        output_path = IMAGES_DIR / f"sdxl_{int(time.time())}.png"
    else:
        output_path = Path(output_path)
    
    image.save(output_path)
    print(f"Image saved to: {output_path}")
    return str(output_path)


def generate_image(prompt: str, output_path: str = None, use_comfyui: bool = False) -> str:
    """
    Main function to generate an image from a text prompt.
    
    Args:
        prompt: Text description of the desired image
        output_path: Optional custom output path
        use_comfyui: If True, try ComfyUI first; otherwise use diffusers
    
    Returns:
        Path to the generated image
    """
    print(f"\n{'='*60}")
    print(f"MiniMotion Image Generator")
    print(f"{'='*60}")
    print(f"Prompt: {prompt[:100]}{'...' if len(prompt) > 100 else ''}")
    print(f"Output: {output_path or 'default'}")
    print(f"{'='*60}\n")
    
    if use_comfyui:
        if check_comfyui_running():
            print("Using ComfyUI API...")
            return generate_with_comfyui(prompt, output_path)
        else:
            print("ComfyUI not available. Falling back to diffusers...")
    
    print("Using diffusers (Stable Diffusion XL)...")
    return generate_with_diffusers(prompt, output_path)


def main():
    parser = argparse.ArgumentParser(description="MiniMotion Image Generator")
    parser.add_argument("prompt", nargs="?", help="Scene description/prompt")
    parser.add_argument("--prompt", "-p", dest="prompt_alt", help="Alternative way to specify prompt")
    parser.add_argument("--output", "-o", help="Output file path")
    parser.add_argument("--comfyui", "-c", action="store_true", help="Use ComfyUI if available")
    parser.add_argument("--install", action="store_true", help="Show installation instructions")
    
    args = parser.parse_args()
    
    if args.install:
        print("""
=== Installation Instructions ===

OPTION 1: ComfyUI (Recommended for GPU)
----------------------------------------
1. Install Git: https://git-scm.com/
2. Install Python 3.10-3.12: https://www.python.org/
3. Clone ComfyUI:
   git clone https://github.com/comfyanonymous/ComfyUI
   cd ComfyUI
4. Install dependencies:
   pip install -r requirements.txt
5. Run ComfyUI:
   python main.py
6. Ensure GPU has 8GB+ VRAM for SDXL

OPTION 2: Diffusers (Simpler setup)
------------------------------------
pip install diffusers torch torchvision

For GPU acceleration (recommended):
pip install diffusers torch --index-url https://download.pytorch.org/whl/cu121

REQUIREMENTS:
- GPU with 8GB+ VRAM recommended
- 20GB+ free disk space for models
""")
        return
    
    prompt = args.prompt or args.prompt_alt
    if not prompt:
        print("Error: No prompt provided.")
        print("Usage: python image_generator.py \"your prompt here\"")
        print("Or: python image_generator.py --install")
        sys.exit(1)
    
    output_path = args.output
    
    try:
        result = generate_image(prompt, output_path, use_comfyui=args.comfyui)
        print(f"\n✓ SUCCESS: Image generated at {result}")
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
