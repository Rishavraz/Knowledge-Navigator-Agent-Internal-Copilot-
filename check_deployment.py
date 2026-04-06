"""
Deployment Readiness Checker and Fixer
Identifies and fixes common errors before deployment.
"""
import os
import sys

def check_and_fix():
    """Check for common errors and fix them."""
    
    print("🔍 Checking deployment readiness...\n")
    
    errors = []
    warnings = []
    fixes = []
    
    # Check 1: Environment file
    if not os.path.exists(".env"):
        errors.append("❌ .env file not found")
        if os.path.exists(".env.example"):
            warnings.append("⚠️  Copy .env.example to .env and configure")
    else:
        print("✅ .env file exists")
    
    # Check 2: Required directories
    required_dirs = ["backend/app", "backend/app/agents", "backend/app/connectors", 
                     "backend/app/services", "backend/app/models"]
    for dir_path in required_dirs:
        if not os.path.exists(dir_path):
            errors.append(f"❌ Missing directory: {dir_path}")
        else:
            print(f"✅ Directory exists: {dir_path}")
    
    # Check 3: __init__.py files
    init_files = [
        "backend/app/__init__.py",
        "backend/app/agents/__init__.py",
        "backend/app/connectors/__init__.py",
        "backend/app/services/__init__.py",
        "backend/app/models/__init__.py",
    ]
    
    for init_file in init_files:
        if not os.path.exists(init_file):
            warnings.append(f"⚠️  Missing {init_file}")
            fixes.append(f"Creating {init_file}")
            os.makedirs(os.path.dirname(init_file), exist_ok=True)
            with open(init_file, 'w') as f:
                f.write('"""Package initialization."""\n')
    
    print("\n📊 Summary:")
    print(f"  Errors: {len(errors)}")
    print(f"  Warnings: {len(warnings)}")
    print(f"  Fixes applied: {len(fixes)}")
    
    if errors:
        print("\n❌ ERRORS:")
        for error in errors:
            print(f"  {error}")
    
    if warnings:
        print("\n⚠️  WARNINGS:")
        for warning in warnings:
            print(f"  {warning}")
    
    if fixes:
        print("\n✅ FIXES APPLIED:")
        for fix in fixes:
            print(f"  {fix}")
    
    if not errors:
        print("\n🎉 Project is deployment ready!")
        return True
    else:
        print("\n❌ Please fix errors before deployment")
        return False

if __name__ == "__main__":
    success = check_and_fix()
    sys.exit(0 if success else 1)
