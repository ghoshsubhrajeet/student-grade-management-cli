import sys
from api_client import APIClient, APIError, APIConnectionError

def run_tests():
    print("=== STARTING INTEGRATION TESTS ===")
    
    # 1. Initialize Client
    client = APIClient(base_url="http://localhost:8081")
    
    # 2. Test Login
    print("\n[Test] Logging in as admin...")
    try:
        res = client.login("admin", "admin123")
        print(f"[OK] Login successful. Token: {res.get('token')[:15]}... Role: {res.get('role')}")
    except Exception as e:
        print(f"[FAIL] Login failed: {e}")
        return False
        
    # 3. Test Get Students
    print("\n[Test] Fetching students as admin...")
    try:
        students = client.get_students()
        print(f"[OK] Fetched {len(students)} students.")
        for s in students:
            print(f"  - Student ID {s.get('id')}: {s.get('firstName')} {s.get('lastName')} ({s.get('email')})")
    except Exception as e:
        print(f"[FAIL] Fetching students failed: {e}")
        return False

    # 4. Test Create Student
    print("\n[Test] Creating new student profile as admin...")
    email = "integration_test@pasadena.edu"
    try:
        new_student = client.create_student(
            first_name="Integration",
            last_name="Test",
            email=email,
            phone_number="626-999-9999",
            address="100 Pasadena Ave, Pasadena, CA"
        )
        student_id = new_student.get("id")
        print(f"[OK] Student created successfully. ID: {student_id}")
    except Exception as e:
        print(f"[FAIL] Student creation failed: {e}")
        return False

    # 5. Test Update Student (Admin should be allowed to modify address/phone)
    print("\n[Test] Updating student details (with address/phone change) as admin...")
    try:
        updated = client.update_student(
            student_id=student_id,
            first_name="Integration",
            last_name="Test Modified",
            email=email,
            phone_number="626-888-8888",
            address="200 Pasadena Ave, Pasadena, CA"
        )
        print(f"[OK] Student updated. New Phone: {updated.get('phoneNumber')}, Address: {updated.get('address')}")
    except Exception as e:
        print(f"[FAIL] Admin student update failed: {e}")
        return False

    # 6. Test Grade Management (Fetch grades, then update one)
    print("\n[Test] Fetching grade list and updating a grade...")
    try:
        grades = client.get_grades()
        print(f"[OK] Found {len(grades)} grade records.")
        if grades:
            first_grade = grades[0]
            grade_id = first_grade.get("id")
            max_points = first_grade.get("assignment", {}).get("maxPoints", 100.0)
            print(f"  - Target Grade ID {grade_id}. Assignment: {first_grade.get('assignment', {}).get('title')} (Max: {max_points})")
            
            # Update score to max_points - 5.0
            test_score = float(max_points - 5.0)
            updated_grade = client.update_grade(grade_id, test_score, "Superb integration test feedback.")
            print(f"[OK] Grade updated. Score: {updated_grade.get('score')} | Feedback: {updated_grade.get('feedback')}")
        else:
            print("[INFO] No grades to update.")
    except Exception as e:
        print(f"[FAIL] Grade update failed: {e}")
        return False

    # 7. Test Role-Based Restrictions: Login as Teacher and try to change phone/address
    print("\n[Test] Logging in as teacher...")
    try:
        client.login("teacher", "teacher123")
        print("[OK] Teacher login successful.")
    except Exception as e:
        print(f"[FAIL] Teacher login failed: {e}")
        return False

    print("[Test] Teacher updating student (modifying phone/address) - Expected to be BLOCKED (403)...")
    try:
        # Teacher tries to change address back
        client.update_student(
            student_id=student_id,
            first_name="Integration",
            last_name="Test Modified",
            email=email,
            phone_number="626-777-7777", # modified phone
            address="200 Pasadena Ave, Pasadena, CA"
        )
        print("[FAIL] Teacher successfully updated sensitive fields (Address/Phone)! Backend should have blocked this.")
        return False
    except APIError as e:
        if e.status_code == 403:
            print(f"[OK] Teacher was correctly blocked with HTTP 403. Message: {e.message}")
        else:
            print(f"[FAIL] Teacher update failed with unexpected code {e.status_code}: {e.message}")
            return False
    except Exception as e:
        print(f"[FAIL] Unexpected exception during teacher restriction test: {e}")
        return False

    # 8. Test Role-Based Restrictions: Login as Student and try to get all users
    print("\n[Test] Logging in as student...")
    try:
        client.login("student@pasadena.edu", "student123")
        print("[OK] Student login successful.")
    except Exception as e:
        print(f"[FAIL] Student login failed: {e}")
        return False

    print("[Test] Student fetching users directory - Expected to be BLOCKED (403)...")
    try:
        client.get_users()
        print("[FAIL] Student successfully fetched users directory! Backend should have blocked this.")
        return False
    except APIError as e:
        if e.status_code == 403:
            print(f"[OK] Student was correctly blocked with HTTP 403. Message: {e.message}")
        else:
            print(f"[FAIL] Student fetch failed with unexpected code {e.status_code}: {e.message}")
            return False
    except Exception as e:
        print(f"[FAIL] Unexpected exception during student restriction test: {e}")
        return False

    # 9. Cleanup: Login as admin and delete the created student
    print("\n[Test] Cleanup: Logging in as admin to delete created student...")
    try:
        client.login("admin", "admin123")
        client.delete_student(student_id)
        print(f"[OK] Student ID {student_id} deleted successfully.")
    except Exception as e:
        print(f"[FAIL] Cleanup failed: {e}")
        return False

    print("\n=== ALL INTEGRATION TESTS PASSED SUCCESSFULLY ===")
    return True

if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
