#!/usr/bin/env python3
"""
Add SHA256 checksums to asset_manifest.json for integrity verification
"""

import json
import hashlib
import os
import sys

def calculate_checksum(file_path):
    """Calculate SHA256 checksum of a file"""
    if not os.path.exists(file_path):
        return None
    
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

def main():
    # Load manifest
    manifest_path = 'asset_manifest.json'
    assets_dir = 'assets'
    
    try:
        with open(manifest_path, 'r') as f:
            manifest = json.load(f)
    except FileNotFoundError:
        print(f"❌ Manifest not found: {manifest_path}")
        return 1
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON: {e}")
        return 1
    
    # Add checksums
    assets = manifest.get("assets", {})
    total_assets = 0
    checksummed_assets = 0
    
    print("🔐 Calculating SHA256 checksums...\n")
    
    for category, category_assets in assets.items():
        for asset_name, asset_data in category_assets.items():
            total_assets += 1
            file_path = os.path.join(assets_dir, asset_data.get("filename", ""))
            
            checksum = calculate_checksum(file_path)
            if checksum:
                asset_data["checksum"] = checksum
                checksummed_assets += 1
                print(f"✅ {asset_name}: {checksum[:16]}...")
            else:
                print(f"⚠️  {asset_name}: File not found")
    
    # Update manifest metadata
    manifest["checksum_algorithm"] = "SHA256"
    manifest["checksummed_assets"] = checksummed_assets
    manifest["total_assets"] = total_assets
    manifest["manifest_updated"] = True
    
    # Save updated manifest
    try:
        with open(manifest_path, 'w') as f:
            json.dump(manifest, f, indent=2)
        
        print(f"\n📊 Summary:")
        print(f"  Total assets: {total_assets}")
        print(f"  Checksummed: {checksummed_assets}")
        print(f"  ✅ Manifest updated: {manifest_path}")
        return 0
    
    except Exception as e:
        print(f"❌ Failed to save manifest: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
