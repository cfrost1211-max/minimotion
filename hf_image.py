"""
Simple Hugging Face Image Generator for MiniMotion
Uses the new InferenceClient API
"""
import os
import sys
import argparse
from pathlib import Path
from huggingface_hub import InferenceClient

def generate_image(prompt, output_path, token=None):
    """Generate image using Hugging Face Inference API"""
    
    if not token:
        token = os.environ.get("HUGGINGFACE_TOKEN")
    
    if not token:
        print("ERROR: No Hugging Face token found!")
        print("Set HUGGINGFACE_TOKEN environment variable or pass --token")
        return False
    
    print(f"Generating image for: {prompt[:50]}...")
    
    client = InferenceClient("stabilityai/stable-diffusion-xl-base-1.0", token=token)
    
    try:
        image = client.text_to_image(
            prompt,
            width=1024,
            height=1024,
            num_inference_steps=30,
            guidance_scale=7.5
        )
        
        # Save image
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        image.save(output_path)
        
        print(f"SUCCESS: Image saved to {output_path}")
        return True
        
    except Exception as e:
        print(f"ERROR: {e}")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate images with Hugging Face")
    parser.add_argument("--prompt", "-p", required=True, help="Image prompt")
    parser.add_argument("--output", "-o", default="output.png", help="Output file path")
    parser.add_argument("--token", "-t", help="Hugging Face token")
    
    args = parser.parse_args()
    
    success = generate_image(args.prompt, args.output, args.token)
    sys.exit(0 if success else 1)
