"""
Asset Extractor - Full-Stack PNG Extraction & Optimization for Game
Extracts PNG assets from URLs, validates them, optimizes for macOS, and auto-scales for gameplay
"""

import os
import threading
import requests
import mimetypes
from urllib.parse import urljoin, urlparse
from io import BytesIO
import time

try:
    from bs4 import BeautifulSoup
    HAS_BEAUTIFULSOUP = True
except ImportError:
    HAS_BEAUTIFULSOUP = False
    print("⚠️  BeautifulSoup not installed. Install with: pip install beautifulsoup4")

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    print("⚠️  Pillow not installed. Install with: pip install Pillow")


# ============================================================================
# IMAGE VALIDATION & SECURITY
# ============================================================================

def validate_image_file(file_bytes, filename):
    """
    Validate that file is a real image (prevent zip bombs and malicious files).
    
    Args:
        file_bytes: Raw file data (bytes)
        filename: Original filename
        
    Returns:
        (is_valid, error_message)
    """
    # Check PNG magic bytes (89 50 4E 47 = PNG header)
    if file_bytes.startswith(b'\x89PNG\r\n\x1a\n'):
        image_type = 'image/png'
    # Check JPEG magic bytes (FF D8 FF)
    elif file_bytes.startswith(b'\xff\xd8\xff'):
        image_type = 'image/jpeg'
    # Check WebP magic bytes (RIFF...WEBP)
    elif b'RIFF' in file_bytes[:4] and b'WEBP' in file_bytes[8:12]:
        image_type = 'image/webp'
    else:
        return False, "❌ File magic bytes don't match image format"
    
    # Verify file extension matches detected type
    _, ext = os.path.splitext(filename)
    ext = ext.lower()
    
    extension_map = {
        'image/png': ['.png'],
        'image/jpeg': ['.jpg', '.jpeg'],
        'image/webp': ['.webp']
    }
    
    if ext not in extension_map.get(image_type, []):
        return False, f"❌ Extension {ext} doesn't match detected type {image_type}"
    
    # Prevent unusually large files (zip bomb signature: file claims to be huge)
    if len(file_bytes) > 50 * 1024 * 1024:  # 50MB limit
        return False, "❌ File exceeds 50MB size limit"
    
    # Try to open with PIL to verify it's not corrupted
    try:
        img = Image.open(BytesIO(file_bytes))
        img.verify()
        return True, "✅ Valid image file"
    except Exception as e:
        return False, f"❌ Image verification failed: {str(e)}"


# ============================================================================
# IMAGE OPTIMIZATION
# ============================================================================

def optimize_image(input_bytes, filename, target_width=None, target_height=None, quality=85):
    """
    Optimize image for game: resize, compress, convert to PNG/WebP.
    
    Args:
        input_bytes: Raw image data
        filename: Original filename
        target_width: Target width (None = maintain aspect ratio)
        target_height: Target height (None = maintain aspect ratio)
        quality: Compression quality (1-100, default 85)
        
    Returns:
        (optimized_bytes, new_filename, size_reduction_percent)
    """
    if not HAS_PIL:
        return input_bytes, filename, 0
    
    try:
        original_size = len(input_bytes)
        img = Image.open(BytesIO(input_bytes))
        
        # Convert RGBA to RGB if needed (WebP compatibility)
        if img.mode in ('RGBA', 'P'):
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
            img = background
        
        # Auto-resize if dimensions provided
        if target_width or target_height:
            img.thumbnail((target_width or img.width, target_height or img.height), Image.Resampling.LANCZOS)
        
        # Optimize and convert
        output = BytesIO()
        name_without_ext = os.path.splitext(filename)[0]
        
        # Use WebP for better compression, fallback to PNG
        try:
            img.save(output, format='WebP', quality=quality, method=6)  # method=6 = slow but best compression
            new_filename = f"{name_without_ext}.webp"
        except:
            img.save(output, format='PNG', optimize=True)
            new_filename = f"{name_without_ext}.png"
        
        optimized_bytes = output.getvalue()
        optimized_size = len(optimized_bytes)
        reduction = ((original_size - optimized_size) / original_size * 100) if original_size > 0 else 0
        
        return optimized_bytes, new_filename, reduction
        
    except Exception as e:
        print(f"❌ Optimization failed for {filename}: {str(e)}")
        return input_bytes, filename, 0


# ============================================================================
# URL EXTRACTION
# ============================================================================

def extract_assets_from_url(url, target_folder, keywords=None, optimize=True, auto_scale=False):
    """
    Extract PNG images from URL matching keywords.
    
    Args:
        url: Target webpage URL
        target_folder: Where to save extracted images
        keywords: List of keywords to match (default: sprite, pixel, background, character)
        optimize: Whether to optimize images (default: True)
        auto_scale: If True, scale to (64, 128) for character sprites
        
    Returns:
        (success, extracted_files, errors)
    """
    if not HAS_BEAUTIFULSOUP:
        return False, [], ["BeautifulSoup not installed"]
    
    if not HAS_PIL and optimize:
        print("⚠️  PIL not available, skipping optimization")
        optimize = False
    
    keywords = keywords or ['sprite', 'pixel', 'background', 'character', 'asset', 'game']
    extracted_files = []
    errors = []
    
    try:
        # Fetch webpage
        print(f"\n🌐 Fetching assets from: {url}")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        img_tags = soup.find_all('img')
        
        if not img_tags:
            return False, [], ["No images found on page"]
        
        print(f"📸 Found {len(img_tags)} images on page, filtering by keywords...")
        
        # Create target folder
        os.makedirs(target_folder, exist_ok=True)
        
        # Filter and download images
        for img in img_tags:
            alt_text = (img.get('alt') or '').lower()
            src = img.get('src') or ''
            filename = os.path.basename(urlparse(src).path)
            
            # Check if image matches keywords
            matches_keyword = any(kw in alt_text or kw in src.lower() or kw in filename.lower() 
                                 for kw in keywords)
            
            if not matches_keyword:
                continue
            
            # Download image
            try:
                img_url = urljoin(url, src)
                print(f"   ⬇️  Downloading: {filename}...", end='', flush=True)
                
                img_response = requests.get(img_url, timeout=10)
                img_response.raise_for_status()
                
                file_bytes = img_response.content
                
                # Validate image
                is_valid, validation_msg = validate_image_file(file_bytes, filename)
                if not is_valid:
                    errors.append(f"{filename}: {validation_msg}")
                    print(f" {validation_msg}")
                    continue
                
                # Optimize if requested
                if optimize:
                    scale_dims = (64, 128) if auto_scale else (None, None)
                    file_bytes, filename, reduction = optimize_image(
                        file_bytes, filename, 
                        target_width=scale_dims[0], 
                        target_height=scale_dims[1]
                    )
                    print(f" ✅ (optimized {reduction:.0f}%)")
                else:
                    # Just auto-scale if requested
                    if auto_scale and HAS_PIL:
                        file_bytes, filename, _ = optimize_image(
                            file_bytes, filename,
                            target_width=64,
                            target_height=128
                        )
                        print(f" ✅ (auto-scaled)")
                    else:
                        print(f" ✅ (saved)")
                
                # Save file
                filepath = os.path.join(target_folder, filename)
                with open(filepath, 'wb') as f:
                    f.write(file_bytes)
                
                extracted_files.append({
                    'filename': filename,
                    'path': filepath,
                    'size': len(file_bytes),
                    'alt': alt_text[:50]
                })
                
            except Exception as e:
                error_msg = f"{filename}: {str(e)}"
                errors.append(error_msg)
                print(f" ❌ {error_msg}")
        
        return len(extracted_files) > 0, extracted_files, errors
        
    except Exception as e:
        return False, [], [f"Failed to fetch URL: {str(e)}"]


# ============================================================================
# BACKGROUND THREADING
# ============================================================================

class AssetExtractorThread(threading.Thread):
    """
    Background thread for extracting assets without freezing game window.
    """
    
    def __init__(self, url, target_folder, callback=None, keywords=None, optimize=True):
        """
        Args:
            url: Asset URL
            target_folder: Save location
            callback: Function to call with (success, extracted_files, errors) when done
            keywords: Keyword filter list
            optimize: Whether to optimize images
        """
        super().__init__(daemon=True)
        self.url = url
        self.target_folder = target_folder
        self.callback = callback
        self.keywords = keywords or ['sprite', 'pixel', 'background', 'character']
        self.optimize = optimize
        self.is_complete = False
        self.result = None
    
    def run(self):
        """Execute extraction in background thread."""
        try:
            self.result = extract_assets_from_url(
                self.url,
                self.target_folder,
                keywords=self.keywords,
                optimize=self.optimize
            )
            self.is_complete = True
            
            if self.callback:
                self.callback(*self.result)
                
        except Exception as e:
            self.result = (False, [], [f"Thread error: {str(e)}"])
            self.is_complete = True
            if self.callback:
                self.callback(False, [], [str(e)])


# ============================================================================
# EXAMPLE USAGE
# ============================================================================

if __name__ == "__main__":
    # Example: Extract assets from a URL
    example_url = "https://example.com/game-assets"
    output_dir = os.path.expanduser("~/Downloads/extracted_assets")
    
    print("=" * 70)
    print("🎮 ASSET EXTRACTOR - Full-Stack PNG Extraction Tool")
    print("=" * 70)
    
    # Option 1: Synchronous extraction
    print("\n📌 Example 1: Synchronous Extraction")
    print(f"   Would extract from: {example_url}")
    print(f"   Save to: {output_dir}")
    
    # Option 2: Background extraction
    print("\n📌 Example 2: Background Extraction (Non-blocking)")
    
    def extraction_callback(success, files, errors):
        if success:
            print(f"✅ Extracted {len(files)} images:")
            for f in files:
                print(f"   - {f['filename']} ({f['size']} bytes)")
        else:
            print(f"❌ Extraction failed: {errors}")
    
    print("   extractor = AssetExtractorThread(url, folder, callback=extraction_callback)")
    print("   extractor.start()  # Runs in background, won't freeze game")
    
    print("\n" + "=" * 70)
    print("✅ Asset Extractor Ready - Import into your game!")
    print("=" * 70)
