import os
import anthropic

print("=== AI CONNECTION DIAGNOSTIC ===")

# 1. Check Library Version
try:
    print(f"Installed Anthropic Library Version: {anthropic.__version__}")
except AttributeError:
    print("Installed Anthropic Library Version: VERY OLD (No version tag found)")

# 2. Check API Key Format
api_key = os.environ.get("ANTHROPIC_API_KEY", "")
if not api_key:
    print("❌ ERROR: No API key found in environment variables!")
else:
    prefix = api_key[:7]
    print(f"API Key starts with: '{prefix}...'")
    if prefix == "sk-ant-":
        print("✅ Key format looks like a valid direct Anthropic key.")
    else:
        print("⚠️ WARNING: This does not look like a standard Anthropic key. Are you using OpenRouter or AWS?")

# 3. Test Connection and Get Allowed Models
try:
    client = anthropic.Anthropic(api_key=api_key)
    print("\nAttempting to connect to Anthropic servers...")
    
    # This asks the server directly: "What models is this key allowed to use?"
    models = client.models.list()
    
    print("\n✅ CONNECTION SUCCESSFUL! Your key has access to these models:")
    for m in models.data:
        print(f"  - {m.id}")
        
except Exception as e:
    print(f"\n❌ CONNECTION FAILED:")
    print(str(e))