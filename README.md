# MiniMotion - AI Miniature Video Factory

**Project Start:** March 9, 2026  
**Goal:** Automated viral miniature video generation

---

## The Pipeline

```
[Topic/Prompt] → [Script Agent] → [Image Agent] → [Animation Agent] → [Voice Agent] → [Assembly] → [Video]
```

---

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run a test video
python pipeline.py --topic "tiny coffee shop"

# 3. Or use interactive mode
python pipeline.py --interactive
```

---

## Requirements

### Minimum
- **Python:** 3.8+
- **RAM:** 8GB (16GB recommended)
- **Storage:** 10GB+ for models and outputs

### Recommended for Full Pipeline
- **GPU:** NVIDIA GPU with 8GB+ VRAM (for SDXL, animation)
- **OS:** Windows 10/11, macOS, or Linux

### Optional Components
| Component | Tool | Notes |
|-----------|------|-------|
| Script Generation | Ollama + Llama 3 | Runs locally, needs ~4GB RAM |
| Image Generation | SDXL via ComfyUI | GPU recommended, 8GB+ VRAM |
| Animation | AnimateDiff/SVD | GPU required |
| Voice | edge-tts (default) | No GPU needed |
| Video Assembly | MoviePy + FFmpeg | No GPU needed |

---

## Installation

### 1. Clone or Navigate to Project

```bash
cd minimotion
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Install Optional Tools

**For Script Generation (Ollama):**
```bash
# Install Ollama
curl https://ollama.ai/install.sh | sh

# Pull Llama 3 model
ollama pull llama3
```

**For Video Processing (FFmpeg):**
```bash
# Windows (via Chocolatey)
choco install ffmpeg

# macOS
brew install ffmpeg

# Linux
sudo apt install ffmpeg
```

---

## Usage

### Basic Usage

```bash
# Generate a video with a single topic
python pipeline.py --topic "tiny coffee shop"

# Process multiple topics from file
python pipeline.py --topic-file topics.txt

# Interactive mode
python pipeline.py --interactive

# Use template scripts (skip Ollama)
python pipeline.py --topic "tiny bakery" --no-ollama
```

### Advanced Options

```bash
# Use specific TTS engine
python pipeline.py --topic "tiny bookstore" --tts pyttsx3

# Enable SDXL image generation (if available)
python pipeline.py --topic "tiny pizza place" --sdxl
```

---

## Pipeline Stages

### Stage 1: Script Generation
- **Input:** Topic (e.g., "tiny coffee shop")
- **Process:** Ollama generates a 30-second video script
- **Fallback:** Template-based script if Ollama unavailable
- **Output:** `output/[topic]_script.txt`

### Stage 2: Image Generation
- **Input:** Script with scene descriptions
- **Process:** SDXL generates keyframe images
- **Fallback:** Placeholder colored images
- **Output:** `images/[topic]_001.png`, `_002.png`, etc.

### Stage 3: Voice Generation
- **Input:** Script narration text
- **Process:** edge-tts converts text to speech
- **Fallback:** pyttsx3 or placeholder audio
- **Output:** `audio/[topic]_voice.mp3`

### Stage 4: Video Assembly
- **Input:** Images + Audio
- **Process:** MoviePy combines into final video
- **Output:** `video/[topic]_video.mp4`

---

## Project Structure

```
minimotion/
├── pipeline.py           # Main coordinator script
├── voice_generator.py     # Voice generation module
├── topics.txt            # List of video topic ideas
├── requirements.txt      # Python dependencies
├── README.md             # This file
│
├── output/               # Generated scripts & results
├── images/               # Generated/stored images
├── audio/                # Generated voiceovers
└── video/                # Final video output
```

---

## Available Topics

See `topics.txt` for 20+ pre-defined miniature video topics including:
- Coffee shops, bakeries, pizza places
- Bookstores, antique shops, flower shops
- Movie theaters, arcades, parks
- Cottages, treehouses, campfires
- And more...

---

## Troubleshooting

### Ollama not responding
```bash
# Check if Ollama is running
ollama list

# Pull a model if needed
ollama pull llama3
```

### TTS not working
```bash
# Install edge-tts explicitly
pip install edge-tts

# Or try offline pyttsx3
pip install pyttsx3
```

### Video encoding issues
```bash
# Install FFmpeg
# Windows: choco install ffmpeg
# macOS: brew install ffmpeg
# Linux: sudo apt install ffmpeg
```

---

## Current Status

| Component | Status | Notes |
|-----------|--------|-------|
| Pipeline Coordinator | ✅ Working | Main script ready |
| Topics List | ✅ Ready | 20+ topics in topics.txt |
| Script Generation | ⚠️ Partial | Template fallback works |
| Image Generation | ⚠️ Placeholder | Needs SDXL/ComfyUI |
| Voice Generation | ⚠️ Partial | edge-tts needs install |
| Video Assembly | ⚠️ Partial | MoviePy needs FFmpeg |

---

## Next Steps

1. Install Ollama and pull Llama 3 for better scripts
2. Install FFmpeg for video processing
3. Set up ComfyUI + SDXL for image generation
4. Test full pipeline end-to-end

---

**Let's make some tiny movies!** 🎬
