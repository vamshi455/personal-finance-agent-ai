#!/usr/bin/env python3
"""
Test script to verify all imports work correctly
Run this before running main.py
"""

import sys
import os
from dotenv import load_dotenv

print("🧪 Testing Personal Finance Agent Imports")
print("=" * 50)

# Load environment variables
load_dotenv()

def test_import(module_name, description):
    """Test importing a module"""
    try:
        __import__(module_name)
        print(f"✅ {module_name:<20} - {description}")
        return True
    except ImportError as e:
        print(f"❌ {module_name:<20} - {description} - ERROR: {e}")
        return False

def test_langchain_imports():
    """Test LangChain specific imports"""
    print("\n🔗 Testing LangChain imports:")
    
    imports_to_test = [
        ("langchain", "Core LangChain"),
        ("langchain_openai", "OpenAI integration"),
        ("langchain_core", "Core components"),
        ("langchain_community", "Community components"),
        ("langchain.prompts", "Prompt templates"),
        ("langchain.chains", "Chain components"),
        ("langchain.tools", "Tool components"),
        ("langchain.agents", "Agent components"),
    ]
    
    all_passed = True
    for module, desc in imports_to_test:
        passed = test_import(module, desc)
        all_passed = all_passed and passed
    
    return all_passed

def test_data_imports():
    """Test data processing imports"""
    print("\n📊 Testing data processing imports:")
    
    imports_to_test = [
        ("pandas", "Data manipulation"),
        ("numpy", "Numerical computing"),
        ("sqlite3", "Database (built-in)"),
        ("json", "JSON handling (built-in)"),
        ("datetime", "Date/time (built-in)"),
        ("re", "Regular expressions (built-in)"),
    ]
    
    all_passed = True
    for module, desc in imports_to_test:
        passed = test_import(module, desc)
        all_passed = all_passed and passed
    
    return all_passed

def test_optional_imports():
    """Test optional imports"""
    print("\n🎯 Testing optional imports:")
    
    imports_to_test = [
        ("sklearn", "Machine learning"),
        ("plotly", "Visualizations"),
        ("pytest", "Testing framework"),
        ("flask", "Web framework"),
        ("streamlit", "Dashboard framework"),
    ]
    
    for module, desc in imports_to_test:
        test_import(module, desc)

def test_specific_langchain_classes():
    """Test specific LangChain classes we use"""
    print("\n🎯 Testing specific LangChain classes:")
    
    try:
        from langchain_openai import ChatOpenAI
        print("✅ ChatOpenAI import successful")
        
        from langchain.prompts import ChatPromptTemplate
        print("✅ ChatPromptTemplate import successful")
        
        from langchain.chains import LLMChain
        print("✅ LLMChain import successful")
        
        from langchain.tools import Tool
        print("✅ Tool import successful")
        
        from langchain.agents import initialize_agent, AgentType
        print("✅ Agent imports successful")
        
        return True
        
    except ImportError as e:
        print(f"❌ LangChain class import failed: {e}")
        return False

def test_openai_setup():
    """Test OpenAI API key setup"""
    print("\n🔑 Testing OpenAI setup:")
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY not found in environment")
        print("💡 Add your API key to .env file: OPENAI_API_KEY=your_key_here")
        return False
    elif api_key == "your-openai-api-key" or api_key == "your_key_here":
        print("❌ OPENAI_API_KEY is placeholder value")
        print("💡 Replace with your actual OpenAI API key")
        return False
    else:
        print(f"✅ OPENAI_API_KEY found (length: {len(api_key)} chars)")
        return True

def test_file_structure():
    """Test that required files exist"""
    print("\n📁 Testing file structure:")
    
    required_files = [
        "main.py",
        "config.py", 
        "database.py",
        "transaction_analyzer.py",
        ".env",
        "data/sample_transactions.csv"
    ]
    
    all_exist = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path} - Missing")
            all_exist = False
    
    return all_exist

def main():
    """Run all tests"""
    print(f"Python version: {sys.version}")
    print(f"Current directory: {os.getcwd()}")
    
    results = []
    
    # Run all tests
    results.append(test_data_imports())
    results.append(test_langchain_imports()) 
    results.append(test_specific_langchain_classes())
    results.append(test_openai_setup())
    results.append(test_file_structure())
    
    test_optional_imports()
    
    # Summary
    print("\n" + "=" * 50)
    if all(results):
        print("🎉 All critical tests passed! Ready to run main.py")
        print("\n💡 Next steps:")
        print("1. Run: python main.py")
        print("2. Or: python config.py")
        print("3. Or: open web_interface.html")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        print("\n🔧 Quick fixes:")
        print("- Install missing packages: pip install langchain-community")
        print("- Set OpenAI API key in .env file")
        print("- Copy missing files from the artifacts")
    
    return all(results)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)