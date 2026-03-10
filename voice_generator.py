# -*- coding: utf-8 -*-
"""
MiniMotion Voice & Sound Generator
====================================
A voice generation system supporting multiple TTS backends:
- Bark (high-quality, GPU recommended)
- pyttsx3 (offline, no GPU needed)
- gTTS (Google TTS, simple)
- edge-tts (Microsoft, high quality, free)

Usage:
    python voice_generator.py --text "Your text here" --backend edge-tts
    python voice_generator.py --test  # Run test with sample voiceover
"""

import os
import argparse
import sys
from pathlib import Path

# Audio output directory
AUDIO_DIR = Path(__file__).parent / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

# Sample voiceover for testing
SAMPLE_VOICEOVER = """Welcome to the miniature world of Starbucks. Watch as tiny baristas craft the perfect cup of coffee, while miniature customers enjoy their drinks in this tiny coffee paradise."""


def generate_bark(text, output_path=None, voice_preset="v2/en_speaker_6"):
    """
    Generate voice using Bark (by Suno AI).
    High-quality voice synthesis with prosody control.
    
    Requirements: pip install bark
    Note: Requires PyTorch, may need GPU for best performance
    """
    try:
        from bark import generate_audio, preload_models
        
        print("Loading Bark models...")
        preload_models()
        
        if output_path is None:
            output_path = AUDIO_DIR / "voiceover_bark.wav"
        
        print(f"Generating voice with Bark...")
        audio_array = generate_audio(text, history_prompt=voice_preset)
        
        # Save as WAV
        import scipy.io.wavfile as wavfile
        wavfile.write(output_path, 24000, audio_array)
        
        print(f"[OK] Bark audio saved to: {output_path}")
        return str(output_path)
        
    except ImportError:
        print("[FAIL] Bark not installed. Install with: pip install bark")
        print("  Note: Requires PyTorch (pip install torch)")
        return None
    except Exception as e:
        print(f"[FAIL] Bark generation failed: {e}")
        return None


def generate_pyttsx3(text, output_path=None, voice_rate=170, voice_volume=1.0):
    """
    Generate voice using pyttsx3 (offline TTS).
    No internet or GPU required.
    
    Requirements: pip install pyttsx3
    """
    try:
        import pyttsx3
        
        if output_path is None:
            output_path = AUDIO_DIR / "voiceover_pyttsx3.wav"
        
        engine = pyttsx3.init()
        
        # Configure voice
        engine.setProperty('rate', voice_rate)
        engine.setProperty('volume', voice_volume)
        
        # Save to file
        engine.save_to_file(text, str(output_path))
        engine.runAndWait()
        
        print(f"[OK] pyttsx3 audio saved to: {output_path}")
        return str(output_path)
        
    except ImportError:
        print("[FAIL] pyttsx3 not installed. Install with: pip install pyttsx3")
        return None
    except Exception as e:
        print(f"[FAIL] pyttsx3 generation failed: {e}")
        return None


def generate_gtts(text, output_path=None, lang="en"):
    """
    Generate voice using Google TTS (gTTS).
    Simple, reliable, but requires internet.
    
    Requirements: pip install gTTS
    """
    try:
        from gtts import gTTS
        
        if output_path is None:
            output_path = AUDIO_DIR / "voiceover_gtts.mp3"
        
        print(f"Generating voice with Google TTS...")
        tts = gTTS(text=text, lang=lang)
        tts.save(str(output_path))
        
        print(f"[OK] gTTS audio saved to: {output_path}")
        return str(output_path)
        
    except ImportError:
        print("[FAIL] gTTS not installed. Install with: pip install gTTS")
        return None
    except Exception as e:
        print(f"[FAIL] gTTS generation failed: {e}")
        return None


def generate_edgetts(text, output_path=None, voice="en-US-AriaNeural"):
    """
    Generate voice using Microsoft Edge TTS.
    High quality, free, supports multiple voices.
    
    Requirements: pip install edge-tts
    """
    try:
        import edge_tts
        import asyncio
        
        if output_path is None:
            output_path = AUDIO_DIR / "voiceover_edge.mp3"
        
        async def generate():
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(str(output_path))
        
        print(f"Generating voice with Edge TTS ({voice})...")
        asyncio.run(generate())
        
        print(f"[OK] Edge TTS audio saved to: {output_path}")
        return str(output_path)
        
    except ImportError:
        print("[FAIL] edge-tts not installed. Install with: pip install edge-tts")
        return None
    except Exception as e:
        print(f"[FAIL] Edge TTS generation failed: {e}")
        return None


def list_edge_voices():
    """List available Microsoft Edge TTS voices."""
    try:
        import edge_tts
        import asyncio
        
        async def list_voices():
            voices = await edge_tts.list_voices()
            for v in sorted(voices, key=lambda x: x.get('Locale', '')):
                if v.get('Locale', '').startswith('en'):
                    print(f"  {v['ShortName']} - {v['Gender']} ({v.get('Locale', 'N/A')})")
        
        asyncio.run(list_voices())
    except ImportError:
        print("edge-tts not installed")


# Backend selection
BACKENDS = {
    "bark": generate_bark,
    "pyttsx3": generate_pyttsx3,
    "gtts": generate_gtts,
    "edge-tts": generate_edgetts,
    "edge": generate_edgetts,  # Alias
}


def main():
    parser = argparse.ArgumentParser(
        description="MiniMotion Voice Generator - Multiple TTS backends"
    )
    parser.add_argument(
        "--text", "-t",
        default=SAMPLE_VOICEOVER,
        help="Text to convert to speech"
    )
    parser.add_argument(
        "--backend", "-b",
        default="edge-tts",
        choices=list(BACKENDS.keys()),
        help="TTS backend to use"
    )
    parser.add_argument(
        "--output", "-o",
        help="Output file path"
    )
    parser.add_argument(
        "--voice",
        default="en-US-AriaNeural",
        help="Voice name (for edge-tts)"
    )
    parser.add_argument(
        "--list-voices",
        action="store_true",
        help="List available Edge TTS voices"
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run test with sample voiceover"
    )
    
    args = parser.parse_args()
    
    if args.list_voices:
        print("Available English Edge TTS voices:")
        list_edge_voices()
        return
    
    if args.test:
        print("=" * 50)
        print("MiniMotion Voice Generator - Test Run")
        print("=" * 50)
        print(f"\nVoiceover text:\n{args.text}\n")
        
        # Try each backend
        results = {}
        for backend_name in BACKENDS.keys():
            print(f"\n--- Testing {backend_name} ---")
            try:
                if backend_name == "edge-tts":
                    result = BACKENDS[backend_name](args.text, voice=args.voice)
                else:
                    result = BACKENDS[backend_name](args.text)
                results[backend_name] = "[OK] Success" if result else "[FAIL] Failed"
            except Exception as e:
                results[backend_name] = f"[FAIL] Error: {e}"
        
        print("\n" + "=" * 50)
        print("Test Results:")
        print("=" * 50)
        for backend, status in results.items():
            print(f"  {backend}: {status}")
        
        return
    
    # Generate voice with specified backend
    if args.backend not in BACKENDS:
        print(f"Unknown backend: {args.backend}")
        print(f"Available: {', '.join(BACKENDS.keys())}")
        sys.exit(1)
    
    print(f"Generating voice with {args.backend}...")
    
    if args.backend in ["edge-tts", "edge"]:
        result = BACKENDS[args.backend](args.text, args.output, args.voice)
    else:
        result = BACKENDS[args.backend](args.text, args.output)
    
    if result:
        print(f"\n[OK] Done! Audio saved to: {result}")
    else:
        print("\n[FAIL] Voice generation failed")
        sys.exit(1)


if __name__ == "__main__":
    main()
