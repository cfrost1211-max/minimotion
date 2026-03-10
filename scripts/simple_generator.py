"""
Simple script generator using templates
"""
import json
import sys
from pathlib import Path

SCRIPT_TEMPLATES = {
    "coffee shop": {
        "scene_description": "hyper-realistic miniature city diorama featuring a tiny coffee shop on a busy street corner; detailed wooden exterior with artisan signage, open cutaway interior with miniature baristas crafting espresso, customers at tiny tables sipping lattes; miniature espresso machines, coffee cups, pastries in glass cases; tiny pedestrians walking, cyclists passing, delivery scooters; warm morning lighting, handcrafted diorama look, 8K macro realism",
        "camera_movement": "slow, smooth rotating orbit shot around the miniature coffee shop; cinematic controlled motion like a macro dolly crane; slight parallax between interior and street; shallow depth of field emphasizing tiny scale",
        "animation_actions": "miniature people walking, sitting at tables, sipping coffee, reading books; baristas steaming milk, pulling espresso shots, handing cups to customers; cyclists pedaling past; leaves and steam subtly moving",
        "sound_ambience": "soft coffee shop ambience; gentle espresso machine sounds; quiet chatter without distinguishable words; distant traffic, bicycle bells; warm acoustic atmosphere",
        "lighting_style": "warm, golden morning sunlight; cinematic macro aesthetic; high saturation, crisp micro-details; realistic handcrafted miniature look; smooth motion, high framerate clarity"
    },
    "bakery": {
        "scene_description": "hyper-realistic miniature city diorama featuring a tiny French bakery on a charming street corner; detailed vintage storefront with fresh bread displays, open cutaway interior with miniature bakers shaping croissants, customers smelling fresh pastries; tiny bread loaves, croissants, cakes in perfect miniature display; tiny pedestrians walking, cyclists passing; warm golden lighting, handcrafted diorama, 8K macro",
        "camera_movement": "smooth orbit shot around bakery exterior; dolly crane movement; focus shifts between interior bakers and street activity; shallow depth of field",
        "animation_actions": "bakers kneading dough, placing bread in ovens, arranging pastries; customers pointing, purchasing, leaving with bags; tiny foot traffic; steam rising from oven",
        "sound_ambience": "gentle bakery sounds; bread crispening; quiet transactions; distant city ambience; warm, inviting atmosphere",
        "lighting_style": "warm golden hour lighting; cozy bakery glow; high detail, macro aesthetic; realistic miniature not toy-like"
    },
    "bookstore": {
        "scene_description": "cozy miniature independent bookstore on a quiet street; floor-to-ceiling shelves filled with tiny books, reading nook with armchair, customers browsing; vintage lamp casting warm light",
        "camera_movement": "slow pan through shelves; pause at reading nook; orbit around exterior; macro focus on book spines",
        "animation_actions": "people browsing shelves, picking books, flipping pages; shopkeeper organizing; turning pages; dust motes in light",
        "sound_ambience": "quiet page turning; soft footsteps; gentle classical music; distant rain on window",
        "lighting_style": "warm lamp light; soft shadows; cozy afternoon atmosphere"
    }
}

def get_script(topic):
    """Get or generate script for topic"""
    topic_lower = topic.lower()
    
    # Find closest match
    for key in SCRIPT_TEMPLATES:
        if key in topic_lower or topic_lower in key:
            return SCRIPT_TEMPLATES[key]
    
    # Default coffee shop template
    return SCRIPT_TEMPLATES["coffee shop"]

def main():
    if len(sys.argv) < 2:
        print("Usage: python script_generator.py <topic>")
        sys.exit(1)
    
    topic = sys.argv[1]
    script = get_script(topic)
    
    # Add topic
    script["topic"] = topic
    
    # Save to JSON
    output_file = Path(f"scripts/{topic.replace(' ', '_')}_script.json")
    output_file.parent.mkdir(exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dump(script, f, indent=2)
    
    print(f"Script saved to {output_file}")
    print(json.dumps(script, indent=2))

if __name__ == "__main__":
    main()
