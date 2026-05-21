
import os
from PIL import Image, ImageDraw, ImageFont

def create_icon(size, filename):
    # Create a dark background with a slight gradient or glow
    image = Image.new('RGBA', (size, size), (13, 17, 23, 255)) # Dark GitHub-style grey/blue
    draw = ImageDraw.Draw(image)
    
    # Draw a glowing circle in the center
    margin = size // 10
    draw.ellipse([margin, margin, size - margin, size - margin], 
                 outline=(88, 166, 255, 100), width=size // 40) # Soft blue glow
    
    # Draw a stylized 'A' or 'Alpha' symbol
    # We'll use a simple geometric 'A' for maximum compatibility
    center = size // 2
    stroke = max(2, size // 15)
    
    # Coordinates for a modern 'A'
    top = (center, size // 4)
    left = (size // 4, 3 * size // 4)
    right = (3 * size // 4, 3 * size // 4)
    bar_left = (size // 3, size // 2 + size // 10)
    bar_right = (2 * size // 3, size // 2 + size // 10)
    
    # Draw the 'A'
    draw.line([left, top, right], fill=(88, 166, 255, 255), width=stroke)
    draw.line([bar_left, bar_right], fill=(88, 166, 255, 255), width=stroke)
    
    # Add some high-tech "corners"
    corner_len = size // 8
    draw.line([(0, 0), (corner_len, 0)], fill=(56, 139, 253, 255), width=2)
    draw.line([(0, 0), (0, corner_len)], fill=(56, 139, 253, 255), width=2)
    draw.line([(size, size), (size - corner_len, size)], fill=(56, 139, 253, 255), width=2)
    draw.line([(size, size), (size, size - corner_len)], fill=(56, 139, 253, 255), width=2)

    image.save(filename)

# Ensure directory exists
os.makedirs('src-tauri/icons', exist_ok=True)

# Generate required sizes
create_icon(32, 'src-tauri/icons/32x32.png')
create_icon(128, 'src-tauri/icons/128x128.png')
create_icon(256, 'src-tauri/icons/128x128@2x.png')

# Create the .ico file (contains multiple sizes)
img32 = Image.open('src-tauri/icons/32x32.png')
img128 = Image.open('src-tauri/icons/128x128.png')
img32.save('src-tauri/icons/icon.ico', format='ICO', sizes=[(32, 32), (128, 128)])
img128.save('src-tauri/icons/icon.icns', format='ICNS')

print("Custom high-tech icons generated successfully.")
