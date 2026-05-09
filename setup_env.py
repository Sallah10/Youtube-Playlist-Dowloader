"""
Setup script to generate a secure SECRET_KEY for the application.
Run this once after cloning the repository.
"""

import os
import secrets
from pathlib import Path

def generate_secret_key():
    """Generate a cryptographically secure random secret key."""
    return secrets.token_hex(32)

def setup_env():
    """Create .env file with a new SECRET_KEY if it doesn't exist."""
    env_file = Path('.env')
    
    if env_file.exists():
        print("✓ .env file already exists. Skipping generation.")
        return
    
    # Generate a secure key
    secret_key = generate_secret_key()
    
    # Create .env file
    env_content = f"""# Flask Secret Key - Generated during setup
# This key is used to sign session cookies and encrypt data
# Keep this secret! Do not commit to version control
SECRET_KEY={secret_key}

# Optional: Custom download directory (relative or absolute path)
# DOWNLOAD_PATH=downloads

# Optional: Flask environment (development or production)
# FLASK_ENV=development
"""
    
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    print("=" * 60)
    print("✓ .env file created successfully!")
    print("=" * 60)
    print(f"Generated SECRET_KEY: {secret_key}")
    print("\nFile location: .env")
    print("\nIMPORTANT:")
    print("- Keep this file secure - it's in .gitignore")
    print("- Do NOT commit .env to version control")
    print("- Each deployment should have its own .env file")
    print("=" * 60)

if __name__ == '__main__':
    setup_env()
