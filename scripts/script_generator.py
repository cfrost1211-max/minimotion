"""MiniMotion Script Generator
Uses Ollama + Llama 3 to generate detailed scripts for miniature video prompts."""

import json
import requests
import sys
import os

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3:8b"


def generate_script(topic: str) -> dict:
    """Generate a miniature video script using Ollama API."""
    
    prompt = f"""Write a miniature video script for a {topic}. 
Output valid JSON with these fields only: topic, scene_description, camera_movement, animation_actions, sound_ambience, lighting_style.
Keep each field to 1-2 sentences. JSON:"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json"
            },
            timeout=180
        )
        
        if response.status_code != 200:
            return {"error": f"Ollama API error: {response.status_code} - {response.text}"}
        
        result = response.json()
        
        # Parse JSON from response
        output = result.get("response", "").strip()
        
        # Try to extract JSON if there's extra text
        if "{" in output and "}" in output:
            start = output.find("{")
            end = output.rfind("}") + 1
            output = output[start:end]
        
        script_data = json.loads(output)
        return script_data
        
    except requests.exceptions.Timeout:
        return {"error": "Timeout: Ollama took too long to respond"}
    except json.JSONDecodeError as e:
        return {"error": f"Failed to parse JSON: {e}", "raw_output": output if 'output' in dir() else "N/A"}
    except Exception as e:
        return {"error": str(e)}


def save_script(script_data: dict, topic: str, output_dir: str = "minimotion/scripts") -> str:
    """Save the script to a JSON file."""
    os.makedirs(output_dir, exist_ok=True)
    
    # Create filename from topic
    filename = topic.lower().replace(" ", "_")
    filepath = os.path.join(output_dir, f"{filename}_script.json")
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(script_data, f, indent=2)
    
    return filepath


def main():
    """Main function to run the script generator."""
    # Get topic from command line or use default
    if len(sys.argv) > 1:
        topic = " ".join(sys.argv[1:])
    else:
        topic = "coffee shop"  # Default topic
    
    print("="*50)
    print("MiniMotion Script Generator")
    print(f"Topic: {topic}")
    print("="*50)
    print("\nGenerating script...\n")
    
    # Generate script
    script_data = generate_script(topic)
    
    if "error" in script_data:
        print(f"ERROR: {script_data['error']}")
        if "raw_output" in script_data:
            print(f"Raw output: {script_data['raw_output']}")
        sys.exit(1)
    
    # Save to file
    filepath = save_script(script_data, topic)
    print(f"SUCCESS: Script saved to {filepath}\n")
    
    # Display the script
    print("-"*50)
    print("GENERATED SCRIPT:")
    print("-"*50)
    print(f"\nTopic: {script_data.get('topic', topic)}")
    print(f"\nScene Description:\n{script_data.get('scene_description', 'N/A')}")
    print(f"\nCamera Movement:\n{script_data.get('camera_movement', 'N/A')}")
    print(f"\nAnimation Actions:\n{script_data.get('animation_actions', 'N/A')}")
    print(f"\nSound/Ambience:\n{script_data.get('sound_ambience', 'N/A')}")
    print(f"\nLighting Style:\n{script_data.get('lighting_style', 'N/A')}")
    print("-"*50)


if __name__ == "__main__":
    main()
