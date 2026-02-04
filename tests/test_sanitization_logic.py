import re
from pathlib import Path

def sanitize_filename(filename: str):
    """
    Simulate the sanitization logic.
    """
    file_ext = Path(filename).suffix
    clean_name = re.sub(r'[^a-zA-Z0-9_\-]', '', Path(filename).stem)
    if not clean_name or clean_name.replace('.', '') == '':
        clean_name = "unnamed_video"
    return f"TIMESTAMP_{clean_name}{file_ext}"

def test_sanitization():
    print("Testing Filename Sanitization...")
    
    test_cases = [
        ("normal_video.mp4", "TIMESTAMP_normal_video.mp4"),
        ("video with spaces.mp4", "TIMESTAMP_videowithspaces.mp4"),
        ("../../etc/passwd.mp4", "TIMESTAMP_etcpasswd.mp4"),
        ("image.png; rm -rf /", "TIMESTAMP_imagepngrm-rf.png"), # Wait, extension logic might be tricky if it sees ; as part of stem or not. Path().suffix takes last dot.
        # "image.png; rm -rf /" -> stem="image.png; rm -rf ", suffix="/"? No.
        # Let's see how pathlib handles it.
        # Path("image.png; rm -rf /").suffix is likely specific to the OS.
        # But our regex logic operates on the stem.
        ("hack@#$%.mov", "TIMESTAMP_hack.mov"),
        ("..", "TIMESTAMP_unnamed_video"), # suffix is empty, stem is .. -> removed -> empty -> unnamed
    ]
    
    for input_name, expected_pattern in test_cases:
        output = sanitize_filename(input_name)
        print(f"Input: '{input_name}' -> Output: '{output}'")
        
        # Verify no special chars (except the ones we added in timestamp/prefix)
        # We check if the core name is safe.
        if ".." in output or "/" in output or "\\" in output:
             print(f"❌ FAILED: Output contains unsafe path components!")
        else:
             print(f"✅ Safe")

def main():
    test_sanitization()

if __name__ == "__main__":
    main()
