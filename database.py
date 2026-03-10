import sqlite3
from datetime import datetime
import hashlib

DB_NAME = "students.db"

def get_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Initialize the database with required tables."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create students table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            course TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create courses table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL UNIQUE,
            duration TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create payments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            date TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)
    
    # Create admin users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    
    # Initialize default admin if not exists
    cursor.execute("SELECT * FROM admin_users WHERE username = ?", ("admin",))
    if not cursor.fetchone():
        hashed_password = hash_password("admin123")
        cursor.execute(
            "INSERT INTO admin_users (username, password_hash) VALUES (?, ?)",
            ("admin", hashed_password)
        )
        conn.commit()
    
    conn.close()

# ==================== AUTHENTICATION FUNCTIONS ====================

def hash_password(password):
    """Hash password using SHA256."""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_admin(username, password):
    """Verify admin credentials."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "SELECT password_hash FROM admin_users WHERE username = ?",
            (username,)
        )
        result = cursor.fetchone()
        
        if result:
            stored_hash = result['password_hash']
            return stored_hash == hash_password(password)
        return False
    except Exception as e:
        print(f"Error verifying admin: {str(e)}")
        return False
    finally:
        conn.close()

# ==================== STUDENT FUNCTIONS ====================

def add_student(name, phone, email, course):
    """Add a new student to the database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO students (name, phone, email, course)
            VALUES (?, ?, ?, ?)
        """, (name, phone, email, course))
        conn.commit()
        return True, "Student added successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def get_students():
    """Retrieve all students from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT id, name, phone, email, course FROM students ORDER BY id DESC")
        students = cursor.fetchall()
        return [dict(student) for student in students]
    except Exception as e:
        print(f"Error fetching students: {str(e)}")
        return []
    finally:
        conn.close()

def get_student_by_id(student_id):
    """Retrieve a specific student by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
        student = cursor.fetchone()
        return dict(student) if student else None
    except Exception as e:
        print(f"Error fetching student: {str(e)}")
        return None
    finally:
        conn.close()

def search_students(search_term):
    """Search students by name, email, or phone."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        search_pattern = f"%{search_term}%"
        cursor.execute("""
            SELECT id, name, phone, email, course 
            FROM students 
            WHERE name LIKE ? OR email LIKE ? OR phone LIKE ?
            ORDER BY name ASC
        """, (search_pattern, search_pattern, search_pattern))
        students = cursor.fetchall()
        return [dict(student) for student in students]
    except Exception as e:
        print(f"Error searching students: {str(e)}")
        return []
    finally:
        conn.close()

def update_student(student_id, name, phone, email, course):
    """Update student information."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            UPDATE students 
            SET name = ?, phone = ?, email = ?, course = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (name, phone, email, course, student_id))
        conn.commit()
        return True, "Student updated successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def delete_student(student_id):
    """Delete a student from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Delete associated payments first
        cursor.execute("DELETE FROM payments WHERE student_id = ?", (student_id,))
        # Delete the student
        cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
        conn.commit()
        return True, "Student deleted successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def get_total_students():
    """Get total number of students."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT COUNT(*) as count FROM students")
        result = cursor.fetchone()
        return result['count'] if result else 0
    except Exception as e:
        print(f"Error counting students: {str(e)}")
        return 0
    finally:
        conn.close()

def get_students_by_course(course_name):
    """Get all students enrolled in a specific course."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT COUNT(*) as count FROM students WHERE course = ?", (course_name,))
        result = cursor.fetchone()
        return result['count'] if result else 0
    except Exception as e:
        print(f"Error counting students by course: {str(e)}")
        return 0
    finally:
        conn.close()

def check_student_exists(name, email):
    """Check if a student with the given name and email already exists."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "SELECT id FROM students WHERE name = ? AND email = ?",
            (name, email)
        )
        return cursor.fetchone() is not None
    except Exception as e:
        print(f"Error checking student existence: {str(e)}")
        return False
    finally:
        conn.close()

# ==================== COURSE FUNCTIONS ====================

def add_course(course_name, duration):
    """Add a new course to the database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO courses (course_name, duration)
            VALUES (?, ?)
        """, (course_name, duration))
        conn.commit()
        return True, "Course added successfully!"
    except sqlite3.IntegrityError:
        return False, "Course already exists!"
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def get_courses():
    """Retrieve all courses from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT id, course_name, duration FROM courses ORDER BY id DESC")
        courses = cursor.fetchall()
        return [dict(course) for course in courses]
    except Exception as e:
        print(f"Error fetching courses: {str(e)}")
        return []
    finally:
        conn.close()

def get_course_names():
    """Retrieve just the course names for dropdown selection."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT course_name FROM courses ORDER BY course_name")
        courses = cursor.fetchall()
        return [course['course_name'] for course in courses]
    except Exception as e:
        print(f"Error fetching course names: {str(e)}")
        return []
    finally:
        conn.close()

def get_total_courses():
    """Get total number of courses."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT COUNT(*) as count FROM courses")
        result = cursor.fetchone()
        return result['count'] if result else 0
    except Exception as e:
        print(f"Error counting courses: {str(e)}")
        return 0
    finally:
        conn.close()

# ==================== PAYMENT FUNCTIONS ====================

def add_payment(student_id, amount, payment_date=None):
    """Add a new payment to the database."""
    if payment_date is None:
        payment_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO payments (student_id, amount, date)
            VALUES (?, ?, ?)
        """, (student_id, amount, payment_date))
        conn.commit()
        return True, "Payment recorded successfully!"
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def get_payments():
    """Retrieve all payments from the database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT p.id, p.student_id, s.name, p.amount, p.date 
            FROM payments p 
            JOIN students s ON p.student_id = s.id 
            ORDER BY p.date DESC
        """)
        payments = cursor.fetchall()
        return [dict(payment) for payment in payments]
    except Exception as e:
        print(f"Error fetching payments: {str(e)}")
        return []
    finally:
        conn.close()

def get_payments_by_student(student_id):
    """Retrieve payments for a specific student."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT id, student_id, amount, date 
            FROM payments 
            WHERE student_id = ? 
            ORDER BY date DESC
        """, (student_id,))
        payments = cursor.fetchall()
        return [dict(payment) for payment in payments]
    except Exception as e:
        print(f"Error fetching student payments: {str(e)}")
        return []
    finally:
        conn.close()

def get_total_payments():
    """Get total amount of all payments."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT SUM(amount) as total FROM payments")
        result = cursor.fetchone()
        return result['total'] if result['total'] else 0.0
    except Exception as e:
        print(f"Error calculating total payments: {str(e)}")
        return 0.0
    finally:
        conn.close()

def get_recent_students(limit=5):
    """Retrieve the most recently added students."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT id, name, phone, email, course, created_at 
            FROM students 
            ORDER BY created_at DESC 
            LIMIT ?
        """, (limit,))
        students = cursor.fetchall()
        return [dict(student) for student in students]
    except Exception as e:
        print(f"Error fetching recent students: {str(e)}")
        return []
    finally:
        conn.close()
def get_monthly_payments():
    """Get payments grouped by month for analytics."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT 
                strftime('%Y-%m', date) as month,
                SUM(amount) as total
            FROM payments
            GROUP BY strftime('%Y-%m', date)
            ORDER BY month DESC
            LIMIT 12
        """)
        results = cursor.fetchall()
        return [dict(row) for row in results]
    except Exception as e:
        print(f"Error fetching monthly payments: {str(e)}")
        return []
    finally:
        conn.close()

def get_students_per_course():
    """Get the count of students per course."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT course, COUNT(*) as count
            FROM students
            WHERE course IS NOT NULL AND course != ''
            GROUP BY course
            ORDER BY count DESC
        """)
        results = cursor.fetchall()
        return {row['course']: row['count'] for row in results}
    except Exception as e:
        print(f"Error fetching students per course: {str(e)}")
        return {}
    finally:
        conn.close()