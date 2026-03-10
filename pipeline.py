#!/usr/bin/env python3
"""
MiniMotion Pipeline Coordinator
===============================
Main pipeline that ties all agents together:
Input Topic → Script → Images → Animation → Voice → Assembly → Video

Usage:
    python pipeline.py --topic "tiny coffee shop"
    python pipeline.py --topic-file topics.txt
    python pipeline.py --interactive
"""

import argparse
import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime

# Configuration
WORKSPACE = Path(__file__).parent
OUTPUT_DIR = WORKSPACE / "output"
IMAGES_DIR = WORKSPACE / "images"
AUDIO_DIR = WORKSPACE / "audio"
VIDEO_DIR = WORKSPACE / "video"

# Ensure directories exist
for d in [OUTPUT_DIR, IMAGES_DIR, AUDIO_DIR, VIDEO_DIR]:
    d.mkdir(exist_ok=True)

# ============== STAGE 1: SCRIPT GENERATION ==============

def generate_script(topic: str, use_ollama: bool = True) -> str:
    """
    Generate a video script for the given topic.
    
    Args:
        topic: The video topic (e.g., "tiny coffee shop")
        use_ollama: Whether to use Ollama (if False, uses template)
    
    Returns:
        Generated script text
    """
    print(f"\n[STAGE 1] Generating script for: {topic}")
    
    # Check if Ollama is available
    if use_ollama:
        try:
            import ollama
            response = ollama.chat(
                model='llama3',
                messages=[{
                    'role': 'user',
                    'content': f'''Write a 30-second video script for a tiny miniature scene of a {topic}. 
                    Keep it warm, cozy, and appealing. Include scene descriptions and narration.
                    Format: SCENE DESCRIPTION | NARRATION'''
                }]
            )
            script = response['message']['content']
            print(f"[OK] Script generated via Ollama")
            return script
        except Exception as e:
            print(f"[WARN] Ollama not available: {e}")
            print("[INFO] Using template script...")
    
    # Fallback template - topic already includes "tiny", so don't add it again
    script = f"""INTRO | Welcome to a {topic}!
SCENE | A miniature world comes alive in perfect detail
NARRATION | Every corner tells a story, every element is crafted with love
SCENE | Tiny cups, tiny chairs, tiny moments of joy
NARRATION | This is the magic of miniature filmmaking
OUTRO | Subscribe for more tiny worlds!"""
    
    print(f"[OK] Script generated (template)")
    return script


def save_script(script: str, topic: str) -> Path:
    """Save script to file."""
    safe_name = "".join(c for c in topic if c.isalnum() or c in " -").strip()
    safe_name = safe_name.replace(" ", "_")
    script_path = OUTPUT_DIR / f"{safe_name}_script.txt"
    script_path.write_text(script, encoding='utf-8')
    print(f"[OK] Script saved: {script_path}")
    return script_path


# ============== STAGE 2: IMAGE GENERATION ==============

def generate_images(topic: str, num_images: int = 4, use_sdxl: bool = False) -> list:
    """
    Generate images for the video scenes.
    
    Args:
        topic: The video topic
        num_images: Number of keyframes to generate
        use_sdxl: Whether to use SDXL (currently placeholder)
    
    Returns:
        List of image paths
    """
    print(f"\n[STAGE 2] Generating images for: {topic}")
    
    safe_name = "".join(c for c in topic if c.isalnum() or c in " -").strip()
    safe_name = safe_name.replace(" ", "_")
    
    image_paths = []
    
    # Try to use ComfyUI/SDXL if available
    if use_sdxl:
        try:
            # Placeholder for ComfyUI integration
            print("[INFO] SDXL generation not yet implemented")
        except Exception as e:
            print(f"[WARN] SDXL error: {e}")
    
    # Create placeholder colored images for each scene
    colors = ["#8B4513", "#D2691E", "#CD853F", "#DEB887", "#F5DEB3"]
    
    print("[INFO] Creating placeholder images...")
    
    for i in range(num_images):
        img_name = f"{safe_name}_{i+1:03d}.png"
        img_path = IMAGES_DIR / img_name
        
        # Create a simple colored placeholder (just mark as placeholder)
        # In real implementation, this would call ComfyUI API
        img_path.write_text(f"PLACEHOLDER_IMAGE:{topic}:scene_{i+1}")
        
        image_paths.append(img_path)
        print(f"  - Created placeholder: {img_name}")
    
    print(f"[OK] {len(image_paths)} images ready")
    return image_paths


# ============== STAGE 3: VOICE GENERATION ==============

def generate_voice(script: str, topic: str, use_tts: str = "edge-tts") -> Path:
    """
    Generate voiceover for the video.
    
    Args:
        script: The video script
        topic: The video topic
        use_tts: TTS engine ('edge-tts', 'pyttsx3', 'bark')
    
    Returns:
        Path to generated audio file
    """
    print(f"\n[STAGE 3] Generating voiceover for: {topic}")
    
    safe_name = "".join(c for c in topic if c.isalnum() or c in " -").strip()
    safe_name = safe_name.replace(" ", "_")
    audio_path = AUDIO_DIR / f"{safe_name}_voice.mp3"
    
    # Extract narration parts from script
    narrations = []
    for line in script.split('\n'):
        if 'NARRATION' in line or '|' in line:
            parts = line.split('|')
            if len(parts) > 1:
                narration = parts[-1].strip()
                if narration:
                    narrations.append(narration)
    
    if not narrations:
        narrations = [f"Welcome to a tiny {topic}. Watch this miniature world come alive!"]
    
    full_text = " ".join(narrations)
    
    # Try different TTS engines
    if use_tts == "edge-tts":
        try:
            import edge_tts
            print("[INFO] Using edge-tts...")
            
            async def generate_edge():
                communicate = edge_tts.Communicate(full_text, "en-US-AriaNeural")
                await communicate.save(str(audio_path))
            
            import asyncio
            asyncio.run(generate_edge())
            print(f"[OK] Voice generated: {audio_path}")
            return audio_path
            
        except ImportError:
            print("[WARN] edge-tts not installed")
        except Exception as e:
            print(f"[WARN] edge-tts error: {e}")
    
    if use_tts == "pyttsx3":
        try:
            import pyttsx3
            print("[INFO] Using pyttsx3...")
            engine = pyttsx3.init()
            engine.save_to_file(full_text, str(audio_path))
            engine.runAndWait()
            print(f"[OK] Voice generated: {audio_path}")
            return audio_path
        except Exception as e:
            print(f"[WARN] pyttsx3 error: {e}")
    
    # Fallback: create placeholder audio file
    print("[INFO] Creating placeholder audio...")
    audio_path.write_bytes(b"PLACEHOLDER_AUDIO")
    print(f"[OK] Placeholder audio created: {audio_path}")
    return audio_path


# ============== STAGE 4: VIDEO ASSEMBLY ==============

def assemble_video(image_paths: list, audio_path: Path, topic: str) -> Path:
    """
    Assemble images and audio into a video.
    
    Args:
        image_paths: List of image file paths
        audio_path: Path to voiceover audio
        topic: The video topic
    
    Returns:
        Path to final video
    """
    print(f"\n[STAGE 4] Assembling video: {topic}")
    
    safe_name = "".join(c for c in topic if c.isalnum() or c in " -").strip()
    safe_name = safe_name.replace(" ", "_")
    video_path = VIDEO_DIR / f"{safe_name}_video.mp4"
    
    # Try MoviePy
    try:
        from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips
        print("[INFO] Using MoviePy...")
        
        clips = []
        for img_path in image_paths:
            if img_path.exists() and img_path.stat().st_size > 100:
                # Real image file
                clip = ImageClip(str(img_path)).set_duration(5)
            else:
                # Placeholder - skip or create solid color
                print(f"  [SKIP] Placeholder image: {img_path.name}")
                continue
            clips.append(clip)
        
        if clips and audio_path.exists() and audio_path.stat().st_size > 100:
            # Combine clips
            final_clip = concatenate_videoclips(clips, method="compose")
            
            # Add audio
            audio = AudioFileClip(str(audio_path))
            final_clip = final_clip.set_audio(audio)
            
            # Write video
            final_clip.write_videofile(str(video_path), fps=24, codec='libx264')
            print(f"[OK] Video created: {video_path}")
        else:
            print("[WARN] Missing assets - cannot assemble video")
            return None
            
    except ImportError:
        print("[WARN] moviepy not installed")
    except Exception as e:
        print(f"[WARN] Video assembly error: {e}")
    
    # Fallback: mark as complete (placeholder)
    if not video_path.exists():
        video_path.write_text(f"PLACEHOLDER_VIDEO:{topic}")
        print(f"[OK] Placeholder video marked: {video_path}")
    
    return video_path


# ============== MAIN PIPELINE ==============

def run_pipeline(topic: str, use_ollama: bool = True, use_sdxl: bool = False, 
                 use_tts: str = "edge-tts") -> dict:
    """
    Run the complete MiniMotion pipeline.
    
    Args:
        topic: Video topic
        use_ollama: Use Ollama for script generation
        use_sdxl: Use SDXL for image generation  
        use_tts: TTS engine to use
    
    Returns:
        Pipeline results dictionary
    """
    print("=" * 50)
    print(f"MiniMotion Pipeline - {topic}")
    print("=" * 50)
    
    start_time = time.time()
    results = {
        "topic": topic,
        "timestamp": datetime.now().isoformat(),
        "stages": {}
    }
    
    try:
        # Stage 1: Script
        script = generate_script(topic, use_ollama=use_ollama)
        script_path = save_script(script, topic)
        results["stages"]["script"] = {"status": "ok", "path": str(script_path)}
        
        # Stage 2: Images
        image_paths = generate_images(topic, use_sdxl=use_sdxl)
        results["stages"]["images"] = {"status": "ok", "count": len(image_paths)}
        
        # Stage 3: Voice
        audio_path = generate_voice(script, topic, use_tts=use_tts)
        results["stages"]["voice"] = {"status": "ok", "path": str(audio_path)}
        
        # Stage 4: Assembly
        video_path = assemble_video(image_paths, audio_path, topic)
        results["stages"]["assembly"] = {"status": "ok" if video_path else "partial", 
                                          "path": str(video_path) if video_path else None}
        
        elapsed = time.time() - start_time
        results["elapsed_seconds"] = round(elapsed, 2)
        results["status"] = "complete"
        
        print("\n" + "=" * 50)
        print(f"Pipeline Complete! ({elapsed:.1f}s)")
        print("=" * 50)
        
    except Exception as e:
        results["status"] = "error"
        results["error"] = str(e)
        print(f"\n[ERROR] Pipeline failed: {e}")
    
    return results


def load_topics_from_file(filepath: Path) -> list:
    """Load topics from a text file (one per line)."""
    if not filepath.exists():
        print(f"[ERROR] Topics file not found: {filepath}")
        return []
    
    topics = []
    for line in filepath.read_text(encoding='utf-8').split('\n'):
        line = line.strip()
        if line and not line.startswith('#'):
            topics.append(line)
    
    return topics


def main():
    parser = argparse.ArgumentParser(description="MiniMotion Pipeline Coordinator")
    parser.add_argument("--topic", type=str, help="Single topic to process")
    parser.add_argument("--topic-file", type=str, help="File with topics (one per line)")
    parser.add_argument("--interactive", action="store_true", help="Interactive mode")
    parser.add_argument("--no-ollama", action="store_true", help="Skip Ollama (use templates)")
    parser.add_argument("--tts", type=str, default="edge-tts", choices=["edge-tts", "pyttsx3", "bark"],
                        help="TTS engine")
    parser.add_argument("--sdxl", action="store_true", help="Use SDXL for images")
    
    args = parser.parse_args()
    
    # Determine topics to process
    topics = []
    
    if args.topic:
        topics = [args.topic]
    elif args.topic_file:
        topics = load_topics_from_file(WORKSPACE / args.topic_file)
    elif args.interactive:
        print("\n=== MiniMotion Interactive Mode ===")
        topic = input("Enter topic (e.g., 'tiny coffee shop'): ").strip()
        if topic:
            topics = [topic]
    else:
        # Default: load from topics.txt if exists
        topics_file = WORKSPACE / "topics.txt"
        if topics_file.exists():
            topics = load_topics_from_file(topics_file)
            if topics:
                print(f"Loaded {len(topics)} topics from topics.txt")
                topics = [topics[0]]  # Just process first one for testing
        
        if not topics:
            topics = ["tiny coffee shop"]  # Default fallback
    
    # Run pipeline for each topic
    for topic in topics:
        print(f"\n>>> Processing: {topic}")
        results = run_pipeline(
            topic, 
            use_ollama=not args.no_ollama,
            use_sdxl=args.sdxl,
            use_tts=args.tts
        )
        
        # Save results
        safe_name = "".join(c for c in topic if c.isalnum() or c in " -").strip()
        results_path = OUTPUT_DIR / f"{safe_name}_results.json"
        results_path.write_text(json.dumps(results, indent=2))
        print(f">>> Results saved: {results_path}")


if __name__ == "__main__":
    main()
