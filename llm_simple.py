import json

def ask_mistral(object_description):
    """
    Simple fallback response when Ollama is not available
    """
    
    # Eco-friendly responses for common objects
    eco_data = {
        "bottle": {
            "name": "Plastic Bottle",
            "description": f"I detected a {object_description}. This is a common recyclable item that should be properly disposed of.",
            "recyclable": "Yes - 100% recyclable plastic",
            "impact": "Takes 450 years to decompose in landfills",
            "reuse": "Use as plant pot, storage container, or bird feeder",
            "carbon_tip": "Recycling one bottle saves enough energy to power a 60W bulb for 6 hours"
        },
        "cup": {
            "name": "Coffee Cup",
            "description": f"I found a {object_description}. Consider using reusable cups to reduce waste.",
            "recyclable": "Partially - paper cups often have plastic lining",
            "impact": "500 billion cups used globally each year",
            "reuse": "Use for organizing small items or as seed starter",
            "carbon_tip": "Switching to reusable cup saves 23kg of CO2 per year"
        },
        "book": {
            "name": "Book",
            "description": f"I detected a {object_description}. Books can be donated or recycled.",
            "recyclable": "Yes - paper is highly recyclable",
            "impact": "Paper production uses 40% of industrial wood harvesting",
            "reuse": "Donate to library, school, or use pages for crafts",
            "carbon_tip": "Recycling 1 ton of paper saves 17 trees"
        },
        "cell phone": {
            "name": "Mobile Phone",
            "description": f"I found a {object_description}. E-waste requires special recycling.",
            "recyclable": "Yes - contains valuable metals like gold and copper",
            "impact": "E-waste is fastest growing waste stream globally",
            "reuse": "Donate, trade-in, or repurpose as dedicated camera/music player",
            "carbon_tip": "Recycling phones recovers precious metals and reduces mining"
        },
        "laptop": {
            "name": "Laptop Computer",
            "description": f"I detected a {object_description}. Electronics should be recycled at e-waste facilities.",
            "recyclable": "Yes - contains recoverable metals and plastics",
            "impact": "Manufacturing one laptop produces 300kg of CO2",
            "reuse": "Donate to schools, sell, or use parts for projects",
            "carbon_tip": "Extending laptop life by 1 year reduces carbon footprint by 30%"
        },
        "chair": {
            "name": "Chair",
            "description": f"I found a {object_description}. Furniture can often be repurposed or donated.",
            "recyclable": "Depends on material - wood, metal, or plastic",
            "impact": "9 million tons of furniture discarded annually in US",
            "reuse": "Refinish, donate to charity, or upcycle into new furniture",
            "carbon_tip": "Reusing furniture saves 80% of carbon vs buying new"
        },
        "tv": {
            "name": "Television",
            "description": f"I detected a {object_description}. TVs contain hazardous materials requiring special disposal.",
            "recyclable": "Yes - must be recycled at e-waste facility",
            "impact": "Contains lead, mercury, and other toxic materials",
            "reuse": "Donate if working, or recycle for parts recovery",
            "carbon_tip": "Proper TV recycling prevents toxic pollution and recovers metals"
        },
        "keyboard": {
            "name": "Keyboard",
            "description": f"I found a {object_description}. Computer accessories can be recycled.",
            "recyclable": "Yes - plastics and metals are recoverable",
            "impact": "E-waste from peripherals growing 20% annually",
            "reuse": "Use for parts, donate, or repurpose keys for art projects",
            "carbon_tip": "Recycling keyboards reduces plastic waste in landfills"
        },
        "mouse": {
            "name": "Computer Mouse",
            "description": f"I detected a {object_description}. Small electronics need proper recycling.",
            "recyclable": "Yes - contains plastics and electronic components",
            "impact": "Small electronics often overlooked in recycling",
            "reuse": "Donate if working, or use for electronics learning projects",
            "carbon_tip": "Recycling mice reduces e-waste and recovers valuable materials"
        },
        "person": {
            "name": "Person",
            "description": "I detected a person. Remember to practice sustainability in your daily life!",
            "recyclable": "N/A - Living being",
            "impact": "Humans generate average 0.74kg of waste per day",
            "reuse": "Share eco-friendly practices with others",
            "carbon_tip": "Small daily actions create massive environmental impact"
        }
    }
    
    # Try to match object description
    object_lower = object_description.lower()
    
    for key, data in eco_data.items():
        if key in object_lower or object_lower in key:
            return data
    
    # Generic response for unknown objects
    return {
        "name": object_description.title(),
        "description": f"I detected a {object_description}. Always consider the environmental impact of this item and look for ways to reduce, reuse, and recycle.",
        "recyclable": "Check local recycling guidelines",
        "impact": "Every item has an environmental footprint - minimize waste",
        "reuse": "Think creatively about repurposing before discarding",
        "carbon_tip": "Reduce, Reuse, Recycle - in that order for maximum impact"
    }
