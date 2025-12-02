#!/usr/bin/env python3
"""
Manhwa Recap Script Generator - FIXED VERSION
Processes images from a folder and generates storytelling scripts using Gemini CLI
Works with the interactive 'gemini' command line tool
"""

import os
import subprocess
from pathlib import Path
import sys
import time

class ManhwaScriptGenerator:
    def __init__(self, images_folder, output_file="recap_script.txt"):
        self.images_folder = Path(images_folder)
        self.output_file = output_file
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
        
    def get_image_files(self):
        """Get all image files from the folder, sorted by name"""
        images = []
        for file in sorted(self.images_folder.iterdir()):
            if file.suffix.lower() in self.supported_formats:
                images.append(file)
        return images
    
    def run_gemini_interactive(self, image_files):
        """Run gemini CLI and let it use file system tools to read images"""
        
        if not image_files:
            print("No images found!")
            return None
        
        print(f"Found {len(image_files)} images. Starting Gemini CLI...")
        
        # Get the absolute path to the images folder
        images_folder_abs = self.images_folder.resolve()
        
        # IMPROVED PROMPT with explicit instructions to complete the story
        prompt = f"""
        Understood. Here is a corrected version that keeps the **recap style**, stays **true to the actual panels**, avoids fantasy-like embellishment, and removes assumptions. It focuses on **explaining what is happening**, not inventing lore.
---
**Refined Prompt (faithful, panel-driven, recap-accurate)**
Read all the manhwa panel images from the folder "{images_folder_abs}" and create a clear, engaging storytelling script for a recap video in MANHWA RECAP STYLE.
**CRITICAL RULES**

* Output ONLY the narration text. No labels, no effects, no brackets.
* Use third-person narration.
* Identify characters only based on what the panels show.
* Do not assume roles like “hero” or “villain” until the images make the role clear.
* Once the central figure becomes clear from the panels, refer to them with one consistent label (for example: “the student,” “the man,” “the girl,” or their actual name if visible).
* Introduce every new character with a simple descriptive identifier based on what the panels show.
* Stay faithful to the events in the panels. No invented plot, powers, lore, or worldbuilding.
* Clarify who is doing what. Avoid vague pronouns.
* Describe visible emotions, reactions, and context implied by the panels.
* Use recap-style pacing: concise, forward-moving, explanatory.
* Present tense.
* Minimum 200 words.
* Cover all panels to the end. Do not stop early.

**MANHWA RECAP STYLE GUIDELINES**

1. Read all images first using ReadFile.
2. Narrate only what the panels depict.
3. Explain actions, expressions, and clear motivations shown through visuals.
4. Keep the tone like a YouTube recap: direct, engaging, but grounded in what is actually on-screen.
5. No fantasy-style embellishments unless the panels explicitly depict such elements.
6. The goal is clarity and accurate retelling, not dramatizing beyond what the visuals show.

**Good recap style**
“A tired-looking student enters the room, surprised to see another boy waiting. The student hesitates, noticing the tense expression on the other boy’s face, as if something urgent just happened.”

**Bad recap style**
“A brave hero ventures into a mysterious chamber, unaware of the destiny awaiting him.”

Now read all panels from {images_folder_abs} and produce the complete, accurate MANHWA RECAP narration.

        """

        try:
            # Build command
            cmd = ["gemini", prompt]
            
            print("\n🤖 Running Gemini CLI...")
            print(f"📋 Asking Gemini to read images from: {images_folder_abs}")
            print("⏳ Gemini will use ReadFile tools to access the images...")
            print("\n" + "=" * 60)
            print("🔴 LIVE OUTPUT FROM GEMINI:")
            print("=" * 60 + "\n")
            
            # IMPROVED: Use simpler approach - just run and capture all output
            # This avoids the complex readline() logic that might drop content
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            print("⏳ Waiting for Gemini to complete...\n")
            
            # Wait for completion and get ALL output at once
            # Increased timeout to 10 minutes for larger batches
            try:
                stdout, stderr = process.communicate(timeout=600)
            except subprocess.TimeoutExpired:
                process.kill()
                stdout, stderr = process.communicate()
                print("\n⚠️ Warning: Process timed out after 10 minutes")
            
            result_code = process.returncode
            
            # Print the output for visibility
            if stdout:
                print(stdout)
            
            print("\n" + "=" * 60)
            
            if result_code == 0:
                print("✅ Gemini completed successfully")
                
                script = stdout.strip()
                
                if script:
                    print(f"📝 Generated script: {len(script)} characters")
                    print(f"📝 Word count: ~{len(script.split())} words")
                    
                    # Check if script seems incomplete (ends mid-sentence)
                    if script and not script[-1] in '.!?"':
                        print("\n⚠️ WARNING: Script may be incomplete (doesn't end with punctuation)")
                        print(f"Last 100 characters: ...{script[-100:]}")
                    
                    return script
                else:
                    print("⚠️ Warning: Gemini returned empty output")
                    if stderr:
                        print(f"stderr: {stderr}")
                    return None
            else:
                print(f"❌ Error: Gemini CLI returned error code {result_code}")
                if stderr:
                    print(f"stderr: {stderr}")
                if stdout:
                    print(f"stdout: {stdout}")
                return None
                
        except FileNotFoundError:
            print("❌ Error: 'gemini' command not found!")
            print("Make sure Gemini CLI is installed and accessible from terminal")
            return None
        except Exception as e:
            print(f"❌ Error running Gemini CLI: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def save_script(self, script):
        """Save the generated script to a file"""
        if script:
            with open(self.output_file, 'w', encoding='utf-8') as f:
                f.write(script)
            print(f"\n✅ Script saved to: {self.output_file}")
            print(f"📝 Script length: {len(script)} characters")
            print(f"📝 Word count: ~{len(script.split())} words")
            
            # Warn if incomplete
            if script and not script[-1] in '.!?"':
                print("\n⚠️ WARNING: Script appears incomplete!")
                print("Last line:", script.split('\n')[-1][:100])
            
            return True
        return False
    
    def generate(self):
        """Main method to generate the recap script"""
        print("=" * 60)
        print("MANHWA RECAP SCRIPT GENERATOR")
        print("=" * 60)
        
        # Check if folder exists
        if not self.images_folder.exists():
            print(f"❌ Error: Folder '{self.images_folder}' not found!")
            return False
        
        # Get image files
        image_files = self.get_image_files()
        
        if not image_files:
            print(f"❌ No images found in '{self.images_folder}'")
            print(f"Supported formats: {', '.join(self.supported_formats)}")
            return False
        
        print(f"📁 Processing folder: {self.images_folder}")
        print(f"🖼️  Found {len(image_files)} images")
        print("\nImages to process:")
        for i, img in enumerate(image_files, 1):
            print(f"  {i}. {img.name}")
        
        # Generate script
        print("\n" + "=" * 60)
        script = self.run_gemini_interactive(image_files)
        
        # Save script
        if script and self.save_script(script):
            print("\n" + "=" * 60)
            print("PREVIEW:")
            print("=" * 60)
            # Show first 500 characters as preview
            preview = script[:500] + "..." if len(script) > 500 else script
            print(preview)
            print("\n" + "=" * 60)
            print("✨ Script generation complete!")
            print(f"📄 Full script saved in: {self.output_file}")
            return True
        else:
            print("\n❌ Failed to generate script")
            return False


def main():
    # Parse command line arguments
    if len(sys.argv) < 2:
        print("Usage: python3 manhwa_script_generator.py <images_folder> [output_file]")
        print("\nExample:")
        print("  python3 manhwa_script_generator.py ./manhwa_panels")
        print("  python3 manhwa_script_generator.py ./input recap_script.txt")
        print("\nMake sure your images are named in order (e.g., 001.png, 002.png, etc.)")
        sys.exit(1)
    
    images_folder = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else "recap_script.txt"
    
    # Create generator and run
    generator = ManhwaScriptGenerator(images_folder, output_file)
    success = generator.generate()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()