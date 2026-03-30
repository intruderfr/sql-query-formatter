#!/usr/bin/env python3
"""
Test examples and demonstrations for SQL Query Formatter & Optimizer
"""

import subprocess
import sys
from pathlib import Path

def run_formatter(args):
    """Run the SQL formatter with given arguments"""
    cmd = [sys.executable, "sql_formatter.py"] + args
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result

def test_basic_formatting():
    """Test basic SQL formatting functionality"""
    print("🧪 Testing Basic Formatting...")
    
    # Test simple query
    result = run_formatter([
        "-q", "select*from users where id=1and status='active'",
        "--no-format"
    ])
    
    if result.returncode != 0:
        print(f"❌ Basic test failed: {result.stderr}")
        return False
    
    print("✅ Basic formatting test passed")
    return True

def test_validation():
    """Test SQL validation functionality"""
    print("🧪 Testing Validation...")
    
    # Test query with syntax errors
    result = run_formatter([
        "-q", "SELECT * FROM users WHERE (",
        "--validate",
        "--no-format"
    ])
    
    if "Validation Errors" not in result.stdout:
        print("❌ Validation test failed - should detect errors")
        return False
    
    print("✅ Validation test passed")
    return True

def test_optimization():
    """Test optimization suggestions"""
    print("🧪 Testing Optimization...")
    
    # Test query that should trigger optimization suggestions
    result = run_formatter([
        "-q", "SELECT * FROM users WHERE name LIKE '%john%'",
        "--optimize",
        "--no-format"
    ])
    
    if "Optimization Suggestions" not in result.stdout:
        print("❌ Optimization test failed - should suggest improvements")
        return False
    
    print("✅ Optimization test passed")
    return True

def demonstrate_features():
    """Demonstrate all major features"""
    print("\n" + "="*60)
    print("🚀 SQL QUERY FORMATTER & OPTIMIZER DEMONSTRATION")
    print("="*60)
    
    examples = [
        {
            "name": "Basic Formatting",
            "query": "select*from users where id=1and status='active'",
            "args": ["-q"]
        },
        {
            "name": "Complex Query with Analysis", 
            "query": "select * from users u,orders o where u.id=o.user_id and name like '%john%'",
            "args": ["-q", "--validate", "--optimize", "--info"]
        },
        {
            "name": "MySQL Dialect",
            "query": "SELECT * FROM users WHERE name REGEXP '^[A-Z]'",
            "args": ["-q", "--dialect", "mysql", "--info"]
        },
        {
            "name": "PostgreSQL with Optimization",
            "query": "UPDATE users SET last_login = NOW()",
            "args": ["-q", "--dialect", "postgresql", "--optimize", "--validate"]
        }
    ]
    
    for example in examples:
        print(f"\n📝 {example['name']}:")
        print("-" * 40)
        print(f"Input: {example['query']}")
        print()
        
        args = example['args'] + [example['query']]
        result = run_formatter(args)
        
        if result.returncode == 0:
            print(result.stdout)
        else:
            print(f"❌ Error: {result.stderr}")

def create_sample_files():
    """Create sample SQL files for testing"""
    print("📁 Creating sample files...")
    
    # Create examples directory
    examples_dir = Path("examples")
    examples_dir.mkdir(exist_ok=True)
    
    # Sample queries
    samples = {
        "simple_select.sql": """
            select*from users where id=1and status='active'
        """,
        "complex_joins.sql": """
            select u.name,u.email,count(o.id)as order_count from users u left join orders o on u.id=o.user_id where u.created_at>'2023-01-01'group by u.id,u.name,u.email order by order_count desc
        """,
        "problematic_query.sql": """
            select * from users where name like '%john%'
        """,
        "update_without_where.sql": """
            UPDATE users SET last_login = NOW()
        """
    }
    
    for filename, content in samples.items():
        file_path = examples_dir / filename
        file_path.write_text(content.strip())
        print(f"  ✅ Created {filename}")

def main():
    """Main test function"""
    print("🎯 SQL Query Formatter & Optimizer - Test Suite")
    print("=" * 50)
    
    # Check if formatter exists
    if not Path("sql_formatter.py").exists():
        print("❌ sql_formatter.py not found in current directory")
        sys.exit(1)
    
    # Run tests
    tests = [
        test_basic_formatting,
        test_validation, 
        test_optimization
    ]
    
    passed = 0
    for test_func in tests:
        if test_func():
            passed += 1
    
    print(f"\n📊 Test Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("🎉 All tests passed!")
        
        # Create sample files
        create_sample_files()
        
        # Run demonstration
        demonstrate_features()
        
        print("\n" + "="*60)
        print("✨ Try these commands to explore more features:")
        print("  python sql_formatter.py -f examples/complex_joins.sql --optimize")
        print("  python sql_formatter.py -f examples/problematic_query.sql --validate --optimize") 
        print("  echo 'SELECT * FROM table' | python sql_formatter.py --stdin --info")
        print("="*60)
    else:
        print("❌ Some tests failed")
        sys.exit(1)

if __name__ == "__main__":
    main()