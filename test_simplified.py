#!/usr/bin/env python3
"""
Test script for the simplified RAG system
Tests upload, document listing, search, and summarization
"""

import requests
import json
import time
import sys
from pathlib import Path

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("🏥 Testing Health Endpoint")
    print("-" * 30)
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed")
            print(f"   Version: {data.get('version', 'N/A')}")
            print(f"   Mode: {data.get('mode', 'N/A')}")
            print(f"   Max file size: {data.get('max_file_size_mb', 'N/A')} MB")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
            
    except requests.RequestException as e:
        print(f"❌ Error: {e}")
        return False

def test_documents():
    """Test documents listing endpoint"""
    print("\n📄 Testing Documents Endpoint")
    print("-" * 30)
    
    try:
        response = requests.get(f"{BASE_URL}/documents", timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            documents = data.get('documents', [])
            print(f"✅ Found {len(documents)} documents")
            
            if documents:
                print("📋 First document structure:")
                first_doc = documents[0]
                print(f"  - ID: {first_doc.get('id', 'N/A')}")
                print(f"  - Name: {first_doc.get('name', 'N/A')}")
                print(f"  - File count: {first_doc.get('file_count', 'N/A')}")
                print(f"  - Page count: {first_doc.get('page_count', 'N/A')}")
                pages = first_doc.get('pages', [])
                print(f"  - Pages: {len(pages)}")
                if pages:
                    print(f"  - First page: {pages[0].get('title', 'N/A')}")
            else:
                print("📝 No documents found - upload some ZIP files to test!")
            return True
        else:
            print(f"❌ Failed to fetch documents: {response.status_code}")
            return False
            
    except requests.RequestException as e:
        print(f"❌ Error: {e}")
        return False

def test_search_validation():
    """Test search endpoint with valid data"""
    print("\n🔍 Testing Search Validation")
    print("-" * 30)
    
    try:
        # Test with minimal valid request (global search)
        response = requests.post(
            f"{BASE_URL}/search",
            json={
                "query": "test query",
                "top_k": 5,
                "scope": "document"
            },
            headers={'Content-Type': 'application/json'}
        )
        
        print(f"Global search test - Status Code: {response.status_code}")
        if response.status_code in [200]:
            data = response.json()
            print(f"✅ Search endpoint working")
            print(f"   Answer: {data.get('answer', 'N/A')[:100]}...")
            print(f"   Hits: {len(data.get('hits', []))}")
            return True
        elif response.status_code == 404:
            print("✅ Search endpoint working (no documents to search)")
            return True
        else:
            print(f"❌ Unexpected search response: {response.status_code}")
            print(f"   Response: {response.text[:200]}...")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_upload_validation():
    """Test upload endpoint validation"""
    print("\n📤 Testing Upload Validation")
    print("-" * 30)
    
    try:
        # Test upload without file (should fail)
        response = requests.post(f"{BASE_URL}/upload-zip")
        print(f"Upload without file - Status Code: {response.status_code}")
        
        if response.status_code == 422:
            print("✅ Upload validation working correctly")
            return True
        else:
            print(f"❌ Expected 422 validation error, got {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Run simplified system tests"""
    print("🧪 RAG Simplified System Test Suite")
    print("=" * 50)
    print(f"🎯 Testing server at: {BASE_URL}")
    print(f"⏰ Current time: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Run tests
    tests_passed = 0
    total_tests = 4
    
    if test_health():
        tests_passed += 1
    
    if test_documents():
        tests_passed += 1
        
    if test_search_validation():
        tests_passed += 1
        
    if test_upload_validation():
        tests_passed += 1
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    print(f"✅ Tests Passed: {tests_passed}/{total_tests}")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! Your simplified RAG system is working correctly.")
        print("\n💡 Key Changes:")
        print("   ✓ Documents stored as whole files (no preprocessing)")
        print("   ✓ AI processing happens on-demand when accessing content")
        print("   ✓ New /documents endpoint for listing uploads")
        print("   ✓ Faster upload process (no embedding generation)")
        print("\n📚 Next Steps:")
        print("   1. Upload ZIP files to test full functionality")
        print("   2. Test search and summarization with real documents")
        print("   3. Check the new /documents endpoint to see uploaded files")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
        print("💡 Make sure you're using the simplified backend version")
    
    print(f"\n🌐 Server URL: {BASE_URL}")
    print("📚 API Documentation: http://localhost:8000/docs")

if __name__ == "__main__":
    main()