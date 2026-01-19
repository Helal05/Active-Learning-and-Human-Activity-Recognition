"""
Test Script - للتجربة السريعة للـ Backend
"""
import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def print_section(title):
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def test_home():
    print_section("Test 1: Home Page")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_system_status():
    print_section("Test 2: System Status")
    response = requests.get(f"{BASE_URL}/api/status")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_add_camera():
    print_section("Test 3: Add Camera")
    data = {
        "camera_id": "cam01",
        "name": "Test Camera",
        "source": "0",  # Webcam
        "fps": 25
    }
    response = requests.post(f"{BASE_URL}/api/cameras/add", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_list_cameras():
    print_section("Test 4: List Cameras")
    response = requests.get(f"{BASE_URL}/api/cameras/list")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_start_camera():
    print_section("Test 5: Start Camera")
    response = requests.post(f"{BASE_URL}/api/cameras/cam01/start")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_camera_status():
    print_section("Test 6: Camera Status")
    response = requests.get(f"{BASE_URL}/api/cameras/cam01/status")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_violations():
    print_section("Test 7: Get Violations")
    response = requests.get(f"{BASE_URL}/api/violations/recent?limit=10")
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Success: {result['success']}")
    print(f"Violations Count: {result['count']}")
    if result['count'] > 0:
        print(f"First violation: {json.dumps(result['violations'][0], indent=2)}")

def test_violation_stats():
    print_section("Test 8: Violation Statistics")
    response = requests.get(f"{BASE_URL}/api/violations/stats?hours=24")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_generate_report():
    print_section("Test 9: Generate AI Report")
    data = {"hours": 24}
    response = requests.post(f"{BASE_URL}/api/reports/generate", json=data)
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Success: {result['success']}")
    print(f"Violation Count: {result.get('violation_count', 0)}")
    print(f"Report Preview: {result.get('report', '')[:200]}...")

def main():
    print("\n" + "🚀"*30)
    print("  ACTIVE LEARNING & HAR - BACKEND TEST")
    print("🚀"*30)
    
    try:
        test_home()
        test_system_status()
        test_add_camera()
        test_list_cameras()
        
        input("\n⏸️  Press Enter to start camera (make sure you have a webcam)...")
        test_start_camera()
        
        input("\n⏸️  Press Enter to check camera status...")
        test_camera_status()
        
        input("\n⏸️  Press Enter to continue (camera will run a bit to detect violations)...")
        
        test_violations()
        test_violation_stats()
        test_generate_report()
        
        print("\n" + "✅"*30)
        print("  ALL TESTS COMPLETED!")
        print("✅"*30)
        
        print("\n📹 To view camera feed, open browser:")
        print("   http://127.0.0.1:5000/api/cameras/cam01/feed")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Cannot connect to server!")
        print("   Make sure test_api.py is running on port 5000")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
