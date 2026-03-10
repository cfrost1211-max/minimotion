#!/usr/bin/env python3
"""
Hugging Face Image Generation for MiniMotion
==============================================

This script provides image generation using Hugging Face's Inference API.
Supports both the free Inference API and local diffusers pipeline.

SETUP INSTRUCTIONS:
-------------------
1. Get a Hugging Face token:
   - Go to https://huggingface.co/settings/tokens
   - Create a new token (read permissions minimum, write for private models)

2. Enable free Inference API (optional for method 1):
   - Go to https://huggingface.co/inference-api
   - The free tier provides limited daily inference

3. Set your token as an environment variable:
   Windows (PowerShell): $env:HUGGINGFACE_TOKEN="your_token_here"
   Windows (CMD):        set HUGGINGFACE_TOKEN=your_token_here
   Linux/Mac:            export HUGGINGFACE_TOKEN="your_token_here"

   Or edit HF_TOKEN variable below directly (not recommended for shared code)

USAGE:
------
# Method 1: Using free Inference API (no local model needed)
python huggingface_image.py --prompt "your prompt here"

# Method 2: Using diffusers library (local, more control)
python huggingface_image.py --diffusers --prompt "your prompt here"

# Save to custom location
python huggingface_image.py --prompt "..." --output "my_image.png"

# Use specific model
python huggingface_image.py --prompt "..." --model "stabilityai/stable-diffusion-3.5-medium"
"""

import argparse
import os
import sys
from pathlib import Path

# =============================================================================
# CONFIGURATION
# =============================================================================

# Default model (SDXL is great for detailed scenes)
DEFAULT_MODEL = "stabilityai/stable-diffusion-xl-base-1.0"

# Alternative models that work well with free inference:
# - "stabilityai/stable-diffusion-3.5-medium" (newer, more detailed)
# - "black-forest-labs/FLUX.1-schnell" (very fast)
# - "runwayml/stable-diffusion-v1-5" (classic, smaller)
# - "prompthero/openjourney-v4" (artistic style)

# Image settings
DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 1024
DEFAULT_STEPS = 30
DEFAULT_GUIDANCE = 7.5

# =============================================================================
# METHOD 1: FREE INFERENCE API (No local model download)
# =============================================================================

def generate_with_inference_api(
    prompt: str,
    token: str,
    model: str = DEFAULT_MODEL,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
    num_inference_steps: int = DEFAULT_STEPS,
    guidance_scale: float = DEFAULT_GUIDANCE,
    negative_prompt: str = "",
    seed: int = None
) -> bytes:
    """
    Generate image using Hugging Face's free Inference API.
    
    This method doesn't require downloading any models - it uses HF's
    cloud inference infrastructure.
    
    Args:
        prompt: Text description of desired image
        token: Your Hugging Face API token
        model: Model to use (must be inference API compatible)
        width: Image width (max varies by model)
        height: Image height
        num_inference_steps: More steps = better quality but slower
        guidance_scale: How closely to follow the prompt (3-10)
        negative_prompt: What to avoid in the image
        seed: For reproducible results
        
    Returns:
        Generated image as bytes (PNG format)
    """
    from huggingface_hub import InferenceApi
    
    if not token:
        raise ValueError(
            "Hugging Face token required! Set HUGGINGFACE_TOKEN environment variable "
            "or pass token directly. Get free token at: https://huggingface.co/settings/tokens"
        )
    
    # Initialize the inference API
    # Note: Not all models support all parameters
    api = InferenceApi(repo_id=model, token=token)
    
    # Build parameters
    params = {
        "prompt": prompt,
        "negative_prompt": negative_prompt if negative_prompt else None,
        "width": width,
        "height": height,
        "num_inference_steps": num_inference_steps,
        "guidance_scale": guidance_scale,
    }
    
    # Add seed if provided
    if seed is not None:
        params["seed"] = seed
    
    # Remove None values
    params = {k: v for k, v in params.items() if v is not None}
    
    print(f"🎨 Generating image with {model}...")
    print(f"   Prompt: {prompt[:80]}...")
    print(f"   Size: {width}x{height}, Steps: {num_inference_steps}")
    
    try:
        # Call the inference API
        image_bytes = api(**params)
        print("✅ Image generated successfully!")
        return image_bytes
    except Exception as e:
        print(f"❌ Error generating image: {e}")
        raise


# =============================================================================
# METHOD 2: DIFFUSERS LIBRARY (Local, CPU fallback)
# =============================================================================

def generate_with_diffusers(
    prompt: str,
    output_path: str = None,
    model: str = DEFAULT_MODEL,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
    num_inference_steps: int = DEFAULT_STEPS,
    guidance_scale: float = DEFAULT_GUIDANCE,
    negative_prompt: str = "",
    seed: int = None,
    use_cpu: bool = True
) -> str:
    """
    Generate image using the diffusers library with local model.
    
    This method downloads the model once and runs locally. Supports CPU
    fallback when GPU is not available.
    
    Args:
        prompt: Text description of desired image
        output_path: Where to save the image
        model: Hugging Face model ID
        width: Image width
        height: Image height  
        num_inference_steps: More steps = better quality
        guidance_scale: Prompt adherence
        negative_prompt: What to avoid
        seed: For reproducibility
        use_cpu: Force CPU usage (auto-detects if False)
        
    Returns:
        Path to saved image
    """
    try:
        from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
        import torch
    except ImportError:
        print("❌ diffusers not installed!")
        print("   Install with: pip install diffusers torch")
        raise
    
    print(f"🖥️  Using diffusers (local inference)")
    print(f"   Model: {model}")
    print(f"   Device: {'CPU' if use_cpu else 'Auto-detect'}")
    
    # Determine device
    if use_cpu:
        device = "cpu"
        print("   ⚠️  Running on CPU (will be slow, consider GPU)")
    else:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        if device == "cpu":
            print("   ⚠️  No CUDA found, falling back to CPU")
    
    # Load pipeline
    print("📦 Loading model (first time downloads ~6GB)...")
    
    try:
        # Try loading with optimized settings
        pipeline = StableDiffusionXLPipeline.from_pretrained(
            model,
            torch_dtype=torch.float32 if device == "cpu" else torch.float16,
            variant="fp16" if device != "cpu" else None,
            use_safetensors=True,
        )
        
        # Use faster scheduler
        pipeline.scheduler = DPMSolverMultistepScheduler.from_config(pipeline.scheduler.config)
        
        # Move to device
        pipeline = pipeline.to(device)
        
        # Optional: Enable attention slicing for lower VRAM
        if device == "cuda":
            pipeline.enable_attention_slicing()
            
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        print("\n💡 Troubleshooting:")
        print("   - Check your internet connection (model download)")
        print("   - Ensure enough disk space (~6GB)")
        print("   - For CPU: Ensure enough RAM (8GB+ recommended)")
        raise
    
    print("✅ Model loaded! Generating image...")
    
    # Set seed for reproducibility
    generator = None
    if seed is not None:
        generator = torch.Generator(device=device).manual_seed(seed)
        print(f"   Seed: {seed}")
    
    # Generate
    print(f"🎨 Generating: {prompt[:60]}...")
    
    result = pipeline(
        prompt=prompt,
        negative_prompt=negative_prompt if negative_prompt else None,
        width=width,
        height=height,
        num_inference_steps=num_inference_steps,
        guidance_scale=guidance_scale,
        generator=generator,
    )
    
    image = result.images[0]
    
    # Save
    if output_path is None:
        # Generate filename from prompt
        safe_name = "".join(c for c in prompt[:30] if c.isalnum() or c in " -_").strip()
        output_path = f"generated_{safe_name}.png"
    
    image.save(output_path)
    print(f"💾 Image saved to: {output_path}")
    
    return output_path


# =============================================================================
# CLI INTERFACE
# =============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Generate images with Hugging Face Stable Diffusion",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument(
        "--prompt", "-p",
        required=True,
        help="Text prompt describing the desired image"
    )
    
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Output file path (default: auto-generated)"
    )
    
    parser.add_argument(
        "--model", "-m",
        default=DEFAULT_MODEL,
        help=f"Model to use (default: {DEFAULT_MODEL})"
    )
    
    parser.add_argument(
        "--diffusers", "-d",
        action="store_true",
        help="Use local diffusers library instead of Inference API"
    )
    
    parser.add_argument(
        "--token", "-t",
        default=None,
        help="Hugging Face token (or set HUGGINGFACE_TOKEN env var)"
    )
    
    parser.add_argument(
        "--width",
        type=int,
        default=DEFAULT_WIDTH,
        help=f"Image width (default: {DEFAULT_WIDTH})"
    )
    
    parser.add_argument(
        "--height",
        type=int,
        default=DEFAULT_HEIGHT,
        help=f"Image height (default: {DEFAULT_HEIGHT})"
    )
    
    parser.add_argument(
        "--steps",
        type=int,
        default=DEFAULT_STEPS,
        help=f"Inference steps (default: {DEFAULT_STEPS})"
    )
    
    parser.add_argument(
        "--guidance", "-g",
        type=float,
        default=DEFAULT_GUIDANCE,
        help=f"Guidance scale (default: {DEFAULT_GUIDANCE})"
    )
    
    parser.add_argument(
        "--negative",
        default="",
        help="Negative prompt (things to avoid)"
    )
    
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducibility"
    )
    
    parser.add_argument(
        "--gpu",
        action="store_true",
        help="Use GPU with diffusers (auto-detects if not specified)"
    )
    
    args = parser.parse_args()
    
    # Get token from args or environment
    token = args.token or os.environ.get("HUGGINGFACE_TOKEN") or os.environ.get("HF_TOKEN")
    
    # Warn about missing token for API mode
    if not args.diffusers and not token:
        print("⚠️  WARNING: No Hugging Face token found!")
        print("   Set HUGGINGFACE_TOKEN environment variable or use --token")
        print("   Get free token: https://huggingface.co/settings/tokens")
        print("   Will attempt anyway (some models work without token)...\n")
    
    try:
        if args.diffusers:
            # Use local diffusers
            output = generate_with_diffusers(
                prompt=args.prompt,
                output_path=args.output,
                model=args.model,
                width=args.width,
                height=args.height,
                num_inference_steps=args.steps,
                guidance_scale=args.guidance,
                negative_prompt=args.negative,
                seed=args.seed,
                use_cpu=not args.gpu
            )
        else:
            # Use free Inference API
            image_bytes = generate_with_inference_api(
                prompt=args.prompt,
                token=token,
                model=args.model,
                width=args.width,
                height=args.height,
                num_inference_steps=args.steps,
                guidance_scale=args.guidance,
                negative_prompt=args.negative,
                seed=args.seed
            )
            
            # Save the image
            if args.output is None:
                safe_name = "".join(c for c in args.prompt[:30] if c.isalnum() or c in " -_").strip()
                args.output = f"generated_{safe_name}.png"
            
            with open(args.output, "wb") as f:
                f.write(image_bytes)
            
            output = args.output
            print(f"💾 Image saved to: {output}")
        
        print(f"\n🎉 Done! Image: {output}")
        
    except Exception as e:
        print(f"\n❌ Failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
