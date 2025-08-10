#!/usr/bin/env python3
"""
VibeCode Model Setup Script
===========================

This script sets up all the required Ollama models for the VibeCode system.
It downloads and configures the multi-agent reasoning models as specified 
in the architecture blueprint.

Models Required:
- Primary Reasoning: qwen2.5-coder:7b, qwen2.5-coder:14b
- Architecture: deepseek-coder-v2:16b, deepseek-coder:7b
- Implementation: codellama:13b
- Compliance: llama3.1:8b
- Adversarial: magicoder:7b
- Testing: codegemma:7b
- Patterns: starcoder2:7b
- Violation Detection: mistral:7b
"""

import subprocess
import sys
import time
import ollama
from typing import List, Dict

class ModelSetupManager:
    """Manages the setup and verification of Ollama models for VibeCode"""
    
    def __init__(self):
        self.required_models = {
            # Primary reasoning models (VRAM)
            "qwen2.5-coder:7b": {
                "vram": "3GB",
                "role": "primary_reasoning",
                "priority": "critical"
            },
            "deepseek-coder-v2:16b": {
                "vram": "4GB", 
                "role": "architecture",
                "priority": "critical"
            },
            "llama3.1:8b": {
                "vram": "1GB",
                "role": "compliance",
                "priority": "critical"
            },
            
            # Rotation pool models (RAM)
            "qwen2.5-coder:14b": {
                "ram": "6GB",
                "role": "heavy_reasoning", 
                "priority": "high"
            },
            "codellama:13b": {
                "ram": "5GB",
                "role": "implementation",
                "priority": "high"
            },
            "magicoder:7b": {
                "ram": "3GB",
                "role": "adversarial",
                "priority": "medium"
            },
            "codegemma:7b": {
                "ram": "3GB",
                "role": "testing",
                "priority": "medium"
            },
            "starcoder2:7b": {
                "ram": "3GB", 
                "role": "patterns",
                "priority": "medium"
            },
            "mistral:7b": {
                "ram": "3GB",
                "role": "violation_detection",
                "priority": "medium"
            },
            "deepseek-coder:7b": {
                "ram": "3GB",
                "role": "backup_reasoning",
                "priority": "low"
            }
        }
        
        self.client = None
    
    def check_ollama_installation(self) -> bool:
        """Check if Ollama is installed and running"""
        try:
            result = subprocess.run(['ollama', '--version'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Ollama found: {result.stdout.strip()}")
                return True
            else:
                print("❌ Ollama not found in PATH")
                return False
        except FileNotFoundError:
            print("❌ Ollama not installed")
            return False
    
    def install_ollama(self):
        """Install Ollama if not present"""
        print("🔄 Installing Ollama...")
        
        if sys.platform.startswith('win'):
            print("Please install Ollama manually from: https://ollama.ai/download/windows")
            print("Then run this script again.")
            sys.exit(1)
        else:
            # Unix-like systems
            try:
                subprocess.run([
                    'curl', '-fsSL', 'https://ollama.ai/install.sh'
                ], check=True)
                subprocess.run(['sh'], input=open('/tmp/ollama_install.sh').read(), 
                             text=True, check=True)
                print("✅ Ollama installed successfully")
            except subprocess.CalledProcessError as e:
                print(f"❌ Failed to install Ollama: {e}")
                sys.exit(1)
    
    def start_ollama_service(self):
        """Start Ollama service"""
        try:
            # Check if service is already running
            result = subprocess.run(['ollama', 'list'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Ollama service is running")
                return True
                
        except Exception:
            pass
        
        print("🔄 Starting Ollama service...")
        try:
            if sys.platform.startswith('win'):
                subprocess.Popen(['ollama', 'serve'], 
                               creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                subprocess.Popen(['ollama', 'serve'], 
                               stdout=subprocess.DEVNULL, 
                               stderr=subprocess.DEVNULL)
            
            # Wait for service to start
            time.sleep(5)
            print("✅ Ollama service started")
            return True
            
        except Exception as e:
            print(f"❌ Failed to start Ollama service: {e}")
            return False
    
    def get_installed_models(self) -> List[str]:
        """Get list of currently installed models"""
        try:
            self.client = ollama.Client()
            models = self.client.list()
            installed = [model['name'] for model in models['models']]
            return installed
        except Exception as e:
            print(f"❌ Failed to get model list: {e}")
            return []
    
    def pull_model(self, model_name: str, retries: int = 3) -> bool:
        """Pull a specific model with retry logic"""
        for attempt in range(retries):
            try:
                print(f"🔄 Pulling {model_name} (attempt {attempt + 1}/{retries})...")
                
                # Use ollama CLI for more reliable downloads
                result = subprocess.run([
                    'ollama', 'pull', model_name
                ], capture_output=True, text=True, timeout=1800)  # 30 min timeout
                
                if result.returncode == 0:
                    print(f"✅ Successfully pulled {model_name}")
                    return True
                else:
                    print(f"❌ Failed to pull {model_name}: {result.stderr}")
                    
            except subprocess.TimeoutExpired:
                print(f"⏱️ Timeout pulling {model_name}, retrying...")
            except Exception as e:
                print(f"❌ Error pulling {model_name}: {e}")
            
            if attempt < retries - 1:
                print(f"🔄 Retrying in 10 seconds...")
                time.sleep(10)
        
        return False
    
    def verify_model(self, model_name: str) -> bool:
        """Verify a model is working correctly"""
        try:
            print(f"🔍 Verifying {model_name}...")
            
            # Simple test generation
            result = subprocess.run([
                'ollama', 'run', model_name, 'print("hello world")'
            ], capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0 and 'hello world' in result.stdout:
                print(f"✅ {model_name} verified working")
                return True
            else:
                print(f"❌ {model_name} verification failed")
                return False
                
        except Exception as e:
            print(f"❌ Error verifying {model_name}: {e}")
            return False
    
    def setup_all_models(self):
        """Setup all required models for VibeCode"""
        print("🚀 Setting up VibeCode Model Infrastructure...")
        print("=" * 60)
        
        # Check Ollama installation
        if not self.check_ollama_installation():
            self.install_ollama()
        
        # Start service
        if not self.start_ollama_service():
            print("❌ Cannot start Ollama service. Please start it manually.")
            sys.exit(1)
        
        # Get currently installed models
        installed_models = self.get_installed_models()
        print(f"📋 Currently installed models: {len(installed_models)}")
        
        # Setup models by priority
        priorities = ['critical', 'high', 'medium', 'low']
        
        for priority in priorities:
            print(f"\n🔧 Setting up {priority} priority models...")
            
            priority_models = {name: info for name, info in self.required_models.items() 
                             if info['priority'] == priority}
            
            for model_name, model_info in priority_models.items():
                if model_name in installed_models:
                    print(f"✅ {model_name} already installed ({model_info['role']})")
                    if not self.verify_model(model_name):
                        print(f"🔄 Re-pulling {model_name} due to verification failure...")
                        self.pull_model(model_name)
                else:
                    print(f"📥 Installing {model_name} for {model_info['role']}...")
                    if not self.pull_model(model_name):
                        if priority == 'critical':
                            print(f"❌ CRITICAL MODEL FAILED: {model_name}")
                            print("VibeCode cannot function without critical models!")
                            sys.exit(1)
                        else:
                            print(f"⚠️ Warning: Failed to install {model_name}")
        
        print("\n" + "=" * 60)
        print("🎉 VibeCode Model Setup Complete!")
        self.print_setup_summary()
    
    def print_setup_summary(self):
        """Print setup summary and next steps"""
        installed = self.get_installed_models()
        
        print(f"\n📊 SETUP SUMMARY")
        print(f"Total models installed: {len(installed)}")
        
        print(f"\n🧠 REASONING AGENTS READY:")
        for model_name, info in self.required_models.items():
            status = "✅" if model_name in installed else "❌"
            print(f"  {status} {model_name} ({info['role']})")
        
        print(f"\n🚀 NEXT STEPS:")
        print(f"1. Run: python vibecode_system.py")
        print(f"2. Open browser: http://localhost:8000")
        print(f"3. Start building revolutionary applications!")
        
        # Memory requirements
        total_vram = sum(int(info.get('vram', '0GB')[:-2]) for info in self.required_models.values() if 'vram' in info)
        total_ram = sum(int(info.get('ram', '0GB')[:-2]) for info in self.required_models.values() if 'ram' in info)
        
        print(f"\n💾 SYSTEM REQUIREMENTS:")
        print(f"  VRAM needed: ~{total_vram}GB")
        print(f"  RAM needed: ~{total_ram}GB")
        print(f"  Storage: ~50GB for all models")

def main():
    """Main setup function"""
    print("🌟 VibeCode Revolutionary Model Setup")
    print("=====================================")
    print("This will download ~50GB of AI models")
    print("Ensure you have sufficient disk space and bandwidth")
    
    response = input("\nContinue with setup? (y/N): ").strip().lower()
    if response not in ['y', 'yes']:
        print("Setup cancelled.")
        sys.exit(0)
    
    setup_manager = ModelSetupManager()
    setup_manager.setup_all_models()

if __name__ == "__main__":
    main()
